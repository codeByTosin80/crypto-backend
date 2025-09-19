from flask import Flask, request, jsonify
from flask_cors import CORS
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Get variables from .env
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL")

# Debug print to confirm env loaded
print("✅ Loaded from .env:")
print("SENDER_EMAIL:", SENDER_EMAIL)
print("APP_PASSWORD:", "******" if APP_PASSWORD else None)  # hide password
print("RECEIVER_EMAIL:", RECEIVER_EMAIL)


@app.route("/api/submit", methods=["POST"])
def submit():
    try:
        data = request.json
        wallet = data.get("wallet")
        issue = data.get("issue")
        user_input = data.get("input")

        # Debug request log
        print("📩 Received submission:")
        print("Wallet:", wallet)
        print("Issue:", issue)
        print("Input:", user_input)

        # Build email
        subject = f"New Support Request: {wallet}"
        body = f"""
        Wallet: {wallet}
        Issue: {issue}
        Input: {user_input}
        """

        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = RECEIVER_EMAIL
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        # Send via Gmail (SSL on port 465)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())

        return jsonify({"message": "✅ Email sent successfully!"})

    except Exception as e:
        print("❌ Error while processing request:", str(e))
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
