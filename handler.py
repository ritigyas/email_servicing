import json
import os
import logging
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# --- Hardcoded SendGrid config ---
SENDGRID_API_KEY = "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"
SENDER_EMAIL = "ritigyas@gmail.com"

def send_email(event, context):
    logger.info(f"Received event: {event}")

    try:
        # Parse the request body
        body_string = event.get('body', '{}')
        if isinstance(body_string, dict):
            body = body_string
        else:
            body = json.loads(body_string)

        receiver_email = body.get('to') or body.get('receiver_email')
        subject = body.get('subject')
        message_text = body.get('message') or body.get('body_text')

        # Validate required fields
        if not all([receiver_email, subject, message_text]):
            logger.error("Missing required fields")
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Missing required fields: to, subject, or message'})
            }

        # Create SendGrid message
        message = Mail(
            from_email=SENDER_EMAIL,
            to_emails=receiver_email,
            subject=subject,
            plain_text_content=message_text
        )

        # Send email
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)

        logger.info(f"SendGrid status: {response.status_code}")

        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'Email sent successfully!', 'status_code': response.status_code})
        }

    except json.JSONDecodeError:
        logger.error("Invalid JSON body")
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'Invalid JSON body'})
        }
    except Exception as e:
        logger.error(f"Error sending email: {e}", exc_info=True)
        return {
            'statusCode': 500,
            'body': json.dumps({'error': f'Internal server error: {str(e)}'})
        }
