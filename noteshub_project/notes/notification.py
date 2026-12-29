import os
from html import escape
from dotenv import load_dotenv

from brevo import Brevo
from brevo.transactional_emails import (
    SendTransacEmailRequestSender,
    SendTransacEmailRequestToItem,
)
from brevo.core.api_error import ApiError


# Load variables from .env
load_dotenv()


BREVO_API_KEY = os.getenv("BREVO_API_KEY")
BREVO_SENDER_EMAIL = os.getenv("BREVO_SENDER_EMAIL")
BREVO_SENDER_NAME = os.getenv(
    "BREVO_SENDER_NAME",
    "NotesHub"
)


def get_brevo_client():
    """
    Create and return the Brevo API client.
    """

    if not BREVO_API_KEY:
        raise ValueError(
            "BREVO_API_KEY is missing from .env"
        )

    return Brevo(
        api_key=BREVO_API_KEY
    )


def send_order_placed_email(order):
    """
    Send an order confirmation email to the student
    after an order is successfully placed.
    """

    user = order.user

    if not user.email:
        print(
            f"Order #{order.id}: user has no email address."
        )
        return False

    if not BREVO_SENDER_EMAIL:
        print(
            "BREVO_SENDER_EMAIL is missing from .env"
        )
        return False

    try:
      client = get_brevo_client()
    except Exception as error:
      print(f"Brevo client error: {error}")
      return False

    note_rows = ""

    for item in order.items.all():

        note_name = escape(item.note.title)
        quantity = item.quantity
        price = item.price

        note_rows += f"""
        <tr>
            <td style="padding:12px;border-bottom:1px solid #eeeeee;">
                {note_name}
            </td>

            <td style="padding:12px;border-bottom:1px solid #eeeeee;text-align:center;">
                {quantity}
            </td>

            <td style="padding:12px;border-bottom:1px solid #eeeeee;text-align:right;">
                ₹{price}
            </td>
        </tr>
        """

    user_name = escape(
        user.get_full_name() or user.username
    )

    order_date = order.created_at.strftime(
        "%d %B %Y, %I:%M %p"
    )

    subject = (
        f"NotesHub – Order #{order.id} Placed Successfully"
    )

    html_content = f"""
    <html>
    <body style="
        margin:0;
        padding:0;
        background:#f4f6fb;
        font-family:Arial, sans-serif;
    ">

        <div style="
            max-width:650px;
            margin:30px auto;
            background:white;
            border-radius:12px;
            overflow:hidden;
            box-shadow:0 4px 15px rgba(0,0,0,0.08);
        ">

            <div style="
                background:#4f46e5;
                padding:25px;
                color:white;
                text-align:center;
            ">
                <h1 style="margin:0;">
                    NotesHub
                </h1>

                <p style="margin:8px 0 0;">
                    Online Notes Selling and Ordering System
                </p>
            </div>


            <div style="padding:30px;">

                <h2 style="color:#222;">
                    Order Placed Successfully 🎉
                </h2>

                <p>
                    Hello <strong>{user_name}</strong>,
                </p>

                <p>
                    Your NotesHub order has been placed
                    successfully.
                </p>


                <div style="
                    background:#f8f9ff;
                    padding:18px;
                    border-radius:8px;
                    margin:20px 0;
                ">

                    <p>
                        <strong>Order ID:</strong>
                        #{order.id}
                    </p>

                    <p>
                        <strong>Status:</strong>
                        {escape(order.status)}
                    </p>

                    <p>
                        <strong>Order Date:</strong>
                        {order_date}
                    </p>

                </div>


                <h3>
                    Ordered Notes
                </h3>


                <table style="
                    width:100%;
                    border-collapse:collapse;
                    margin-top:15px;
                ">

                    <thead>
                        <tr style="
                            background:#f1f3f9;
                        ">

                            <th style="
                                padding:12px;
                                text-align:left;
                            ">
                                Note
                            </th>

                            <th style="
                                padding:12px;
                                text-align:center;
                            ">
                                Quantity
                            </th>

                            <th style="
                                padding:12px;
                                text-align:right;
                            ">
                                Price
                            </th>

                        </tr>
                    </thead>

                    <tbody>
                        {note_rows}
                    </tbody>

                </table>


                <div style="
                    margin-top:25px;
                    padding:18px;
                    background:#eef2ff;
                    border-radius:8px;
                    text-align:right;
                ">

                    <strong style="font-size:18px;">
                        Total Amount:
                        ₹{order.total_amount}
                    </strong>

                </div>


                <p style="
                    margin-top:30px;
                    color:#666;
                ">
                    Thank you for using NotesHub.
                </p>

            </div>


            <div style="
                padding:18px;
                text-align:center;
                background:#f8f8f8;
                color:#777;
                font-size:13px;
            ">
                © NotesHub
            </div>

        </div>

    </body>
    </html>
    """

    try:

        result = client.transactional_emails.send_transac_email(

            subject=subject,

            html_content=html_content,

            sender=SendTransacEmailRequestSender(
                name=BREVO_SENDER_NAME,
                email=BREVO_SENDER_EMAIL,
            ),

            to=[
                SendTransacEmailRequestToItem(
                    email=user.email,
                    name=user_name,
                )
            ],
        )

        print(f"Order #{order.id}: Brevo API response received.")
        print("Brevo Message ID:", result.message_id)
        print("Recipient email:", user.email)
        print("Check Brevo Transactional > Logs for delivery status.")

        return True

    except ApiError as error:

        print(
            f"Brevo API error while sending "
            f"order email: {error}"
        )

        return False

    except Exception as error:

        print(
            f"Unexpected error while sending "
            f"order email: {error}"
        )

        return False


def send_order_cancelled_email(order):
    """
    Send an order cancellation email to the student
    after an order is successfully cancelled.
    """

    user = order.user

    if not user.email:
        print(
            f"Order #{order.id}: user has no email address."
        )
        return False

    if not BREVO_SENDER_EMAIL:
        print(
            "BREVO_SENDER_EMAIL is missing from .env"
        )
        return False

    try:
      client = get_brevo_client()
    except Exception as error:
      print(f"Brevo client error: {error}")
      return False

    note_rows = ""

    for item in order.items.all():

        note_name = escape(item.note.title)
        quantity = item.quantity

        note_rows += f"""
        <tr>
            <td style="padding:12px;border-bottom:1px solid #eeeeee;">
                {note_name}
            </td>

            <td style="padding:12px;border-bottom:1px solid #eeeeee;text-align:center;">
                {quantity}
            </td>
        </tr>
        """

    user_name = escape(
        user.get_full_name() or user.username
    )

    cancellation_date =  (
        "Your order was cancelled successfully"
    )

    subject = (
        f"NotesHub – Order #{order.id} Cancelled"
    )

    html_content = f"""
    <html>
    <body style="
        margin:0;
        padding:0;
        background:#f4f6fb;
        font-family:Arial, sans-serif;
    ">

        <div style="
            max-width:650px;
            margin:30px auto;
            background:white;
            border-radius:12px;
            overflow:hidden;
            box-shadow:0 4px 15px rgba(0,0,0,0.08);
        ">

            <div style="
                background:#4f46e5;
                padding:25px;
                color:white;
                text-align:center;
            ">
                <h1 style="margin:0;">
                    NotesHub
                </h1>

                <p style="margin:8px 0 0;">
                    Order Cancellation
                </p>
            </div>


            <div style="padding:30px;">

                <h2>
                    Order Cancelled
                </h2>

                <p>
                    Hello <strong>{user_name}</strong>,
                </p>

                <p>
                    Your NotesHub order has been cancelled
                    successfully.
                </p>


                <div style="
                    background:#f8f9ff;
                    padding:18px;
                    border-radius:8px;
                    margin:20px 0;
                ">

                    <p>
                        <strong>Order ID:</strong>
                        #{order.id}
                    </p>

                    <p>
                        <strong>Status:</strong>
                        {escape(order.status)}
                    </p>

                    <p>
                        <strong>Cancellation Date:</strong>
                        {cancellation_date}
                    </p>

                    <p>
                        <strong>Total Amount:</strong>
                        ₹{order.total_amount}
                    </p>

                </div>


                <h3>
                    Cancelled Notes
                </h3>


                <table style="
                    width:100%;
                    border-collapse:collapse;
                    margin-top:15px;
                ">

                    <thead>
                        <tr style="
                            background:#f1f3f9;
                        ">

                            <th style="
                                padding:12px;
                                text-align:left;
                            ">
                                Note
                            </th>

                            <th style="
                                padding:12px;
                                text-align:center;
                            ">
                                Quantity
                            </th>

                        </tr>
                    </thead>

                    <tbody>
                        {note_rows}
                    </tbody>

                </table>


                <p style="
                    margin-top:30px;
                    color:#666;
                ">
                    Thank you for using NotesHub.
                </p>

            </div>


            <div style="
                padding:18px;
                text-align:center;
                background:#f8f8f8;
                color:#777;
                font-size:13px;
            ">
                © NotesHub
            </div>

        </div>

    </body>
    </html>
    """

    try:

        result = client.transactional_emails.send_transac_email(

            subject=subject,

            html_content=html_content,

            sender=SendTransacEmailRequestSender(
                name=BREVO_SENDER_NAME,
                email=BREVO_SENDER_EMAIL,
            ),

            to=[
                SendTransacEmailRequestToItem(
                    email=user.email,
                    name=user_name,
                )
            ],
        )


        print(f"Order #{order.id}: Brevo API response received.")
        print("Brevo Message ID:", result.message_id)
        print("Recipient email:", user.email)
        print("Check Brevo Transactional > Logs for delivery status.")

        return True


    except ApiError as error:

        print(
            f"Brevo API error while sending "
            f"cancellation email: {error}"
        )

        return False

    except Exception as error:

        print(
            f"Unexpected error while sending "
            f"cancellation email: {error}"
        )

        return False