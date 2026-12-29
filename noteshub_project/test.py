import os
from dotenv import load_dotenv

from brevo import Brevo
from brevo.transactional_emails import (
    SendTransacEmailRequestSender,
    SendTransacEmailRequestToItem,
)
from brevo.core.api_error import ApiError


# Load .env
load_dotenv()


API_KEY = os.getenv("BREVO_API_KEY")
SENDER_EMAIL = os.getenv("BREVO_SENDER_EMAIL")
SENDER_NAME = os.getenv(
    "BREVO_SENDER_NAME",
    "NotesHub"
)
TEST_EMAIL = os.getenv("TEST_EMAIL")


if not API_KEY:
    print("ERROR: BREVO_API_KEY is missing from .env")
    exit()


if not SENDER_EMAIL:
    print(
        "ERROR: BREVO_SENDER_EMAIL is missing from .env"
    )
    exit()


if not TEST_EMAIL:
    print(
        "ERROR: TEST_EMAIL is missing from .env"
    )
    exit()


client = Brevo(
    api_key=API_KEY
)


try:

    result = client.transactional_emails.send_transac_email(

        subject="NotesHub – Brevo API Test",

        html_content="""
        <html>
        <body style="
            font-family:Arial, sans-serif;
            padding:30px;
        ">

            <h2>NotesHub Brevo Test</h2>

            <p>
                This is a test email from the
                NotesHub Django project.
            </p>

            <p>
                If you received this email,
                the Brevo API integration is working.
            </p>

        </body>
        </html>
        """,

        sender=SendTransacEmailRequestSender(
            name=SENDER_NAME,
            email=SENDER_EMAIL,
        ),

        to=[
            SendTransacEmailRequestToItem(
                email=TEST_EMAIL,
                name="NotesHub Test User",
            )
        ],
    )

    print("SUCCESS: Brevo email accepted.")

    print(
        "Brevo Message ID:",
        result.message_id
    )


except ApiError as error:

    print("BREVO API ERROR:")
    print(error)


except Exception as error:

    print("UNEXPECTED ERROR:")
    print(error)