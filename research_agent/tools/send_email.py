import smtplib
from email.message import EmailMessage
from email.utils import formataddr
from typing import List

from ..config import Config
from ..models import Paper, Evaluation, EmailRecord
from ..database import Database


def send_email(config: Config, papers: List[Paper], evaluations: List[Evaluation],
               db: Database) -> bool:
    """Send email with paper summaries.

    Takes a list of papers and their evaluations. The "to" field is fixed
    (minimum privilege principle) - the agent cannot specify recipients.

    Returns True if email sent successfully, False otherwise.
    """
    if not config.sender_email or not config.recipient_email:
        return False

    if not papers or not evaluations:
        # Don't send empty emails
        return False

    # Create email message
    msg = EmailMessage()
    msg["From"] = formataddr(("Research Agent", config.sender_email))
    msg["To"] = config.recipient_email

    # Build subject and body
    subject = f"Daily Research Papers - {len(papers)} new finds"
    msg["Subject"] = subject

    # Generate HTML body
    html_body = _generate_html_body(papers, evaluations)
    msg["Content-Type"] = "text/html; charset=utf-8"
    msg.set_content(html_body)

    # Send email
    try:
        smtp = smtplib.SMTP(config.smtp_server, config.smtp_port, timeout=30)
        try:
            smtp.starttls()
            if config.smtp_username and config.smtp_password:
                smtp.login(config.smtp_username, config.smtp_password)

            smtp.send_message(msg)
        finally:
            smtp.close()

        # Log individual papers
        from datetime import datetime
        for paper, eval in zip(papers, evaluations):
            record = EmailRecord(
                paper_id=paper.id,
                sent_at=datetime.now(),
                recipient=config.recipient_email,
                subject=subject
            )
            db.log_email(record)

        return True

    except Exception as e:
        print(f"Failed to send email: {e}")
        return False


def _generate_html_body(papers: List[Paper], evaluations: List[Evaluation]) -> str:
    """Generate HTML email body with paper summaries."""
    if len(papers) != len(evaluations):
        # Mismatch - shouldn't happen, but handle gracefully
        evaluations = evaluations[:len(papers)] + [Evaluation(p.id, 0, "N/A", []) for p in papers[len(evaluations):]]

    html = """
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6;">
    <h1 style="color: #2c3e50;">Daily Research Paper Digest</h1>
    <p style="color: #7f8c8d;">Your personal collection of relevant papers.</p>
    <hr style="border: 1px solid #ecf0f1;">
    """

    for i, (paper, eval) in enumerate(zip(papers, evaluations), 1):
        html += f"""
        <div style="margin: 20px 0; padding: 15px; background: #f8f9fa; border-radius: 5px;">
        <h2 style="margin: 0 0 10px 0; color: #2980b9;">{i}. {paper.title}</h2>
        <p style="margin: 5px 0;"><strong>Authors:</strong> {", ".join(paper.authors)}</p>
        <p style="margin: 5px 0;"><strong>Relevance:</strong> {eval.relevance:.1%}</p>
        <p style="margin: 5px 0;"><strong>Why relevant:</strong> {eval.reason}</p>
        <p style="margin: 5px 0;"><a href="{paper.url}" style="color: #3498db;">Read Paper</a></p>
        <hr style="border: none; border-top: 1px solid #ecf0f1; margin: 10px 0;">
        </div>
        """

    html += """
    <hr style="border: 1px solid #ecf0f1;">
    <p style="color: #95a5a6; font-size: 12px; text-align: center;">
    This email was sent by an automated agent. Please don't reply.
    </p>
    </body>
    </html>
    """

    return html