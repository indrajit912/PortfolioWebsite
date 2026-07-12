import requests
from flask import current_app

class EmailService:
    """Service to handle all outgoing email notifications using the Hermes API."""

    @staticmethod
    def send_email(to_emails, subject, body_html=None, body_text=None, from_name="Indrajit Ghosh Portfolio", from_email=None):
        """Sends an email using the Hermes `/api/v1/send-email` API endpoint."""
        api_url = current_app.config.get('HERMES_BASE_URL')
        api_key = current_app.config.get('HERMES_API_KEY')
        bot_id = current_app.config.get('HERMES_EMAILBOT_ID')

        to_list = to_emails if isinstance(to_emails, list) else [to_emails]

        # In developer mode or if not configured, simulate email output by printing to console
        if not api_url or not api_key:
            current_app.logger.warning(
                "Hermes Email Service is not configured. "
                "Simulating email dispatch to: %s | Subject: %s", to_list, subject
            )
            print(f"\n--- [Hermes Email Bot Mock] To: {to_list} | Subject: {subject} ---")
            if from_email:
                print(f"From: {from_email}")
            if body_text:
                print(f"Plaintext Body:\n{body_text}")
            if body_html:
                print(f"HTML Body:\n{body_html}")
            print("-------------------------------------------------------------\n")
            return {"success": True, "mocked": True}

        endpoint = f"{api_url.rstrip('/')}/api/v1/send-email"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "to": to_list,
            "subject": subject,
            "from_name": from_name
        }

        if from_email:
            payload["from_email"] = from_email
        if bot_id:
            payload["bot_id"] = bot_id
        if body_html:
            payload["email_html_text"] = body_html
        if body_text:
            payload["email_plain_text"] = body_text

        try:
            response = requests.post(endpoint, headers=headers, json=payload, timeout=12)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            current_app.logger.error("Hermes Email API failed to dispatch message: %s", str(e))
            raise e

    @classmethod
    def send_customer_otp(cls, email, name, otp):
        """Sends an OTP to a customer for portal authentication."""
        subject = "Your Portal Verification Code - OTP"
        body_html = f"""
        <html>
            <body style="font-family: 'Outfit', 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #e4e6eb; background-color: #0a0c10; padding: 30px;">
                <div style="max-width: 600px; margin: 0 auto; border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 12px; background-color: #12151e; overflow: hidden; box-shadow: 0 8px 30px rgba(0,0,0,0.5);">
                    <div style="background-color: #0a0c10; padding: 25px; text-align: center; border-bottom: 1px solid rgba(255, 255, 255, 0.06);">
                        <h1 style="margin: 0; font-size: 24px; color: #ffffff; font-weight: bold; letter-spacing: -0.5px;">Indrajit<span style="color: #7a52f4;">Ghosh</span> Portal</h1>
                    </div>
                    <div style="padding: 35px; color: #a4abbd;">
                        <h2 style="color: #ffffff; margin-top: 0; font-size: 20px;">Welcome Back, {name}!</h2>
                        <p style="font-size: 15px;">You requested access to your Project Management Portal. Please enter the following One-Time Password (OTP) to complete your verification and securely log in:</p>
                        
                        <div style="background: rgba(122, 82, 244, 0.08); border: 1px solid rgba(122, 82, 244, 0.25); padding: 20px; text-align: center; margin: 30px 0; border-radius: 8px;">
                            <span style="font-size: 36px; font-weight: 800; letter-spacing: 6px; color: #00e5ff; font-family: monospace; display: block;">{otp}</span>
                        </div>
                        
                        <p style="font-size: 13px; color: #6f768a;">This verification code is strictly valid for <b>10 minutes</b>. Do not share this OTP with anyone.</p>
                    </div>
                    <div style="background-color: #06070a; padding: 20px; text-align: center; font-size: 12px; color: #6f768a; border-top: 1px solid rgba(255, 255, 255, 0.04);">
                        Developed & Maintained by Indrajit Ghosh (Postdoc Fellow, IIT Kanpur)
                    </div>
                </div>
            </body>
        </html>
        """
        body_text = f"Hello {name},\n\nYour One-Time Password (OTP) to access the project portal is: {otp}\n\nThis code is valid for 10 minutes."
        return cls.send_email(email, subject, body_html=body_html, body_text=body_text)

    @classmethod
    def send_admin_otp(cls, email, otp, purpose="login"):
        """Sends an OTP to the administrator for login or password recovery."""
        action = "Log In" if purpose == "login" else "Reset Your Password"
        subject = f"Admin Portal Security Verification - OTP for {action}"
        body_html = f"""
        <html>
            <body style="font-family: 'Outfit', 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #e4e6eb; background-color: #0a0c10; padding: 30px;">
                <div style="max-width: 600px; margin: 0 auto; border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 12px; background-color: #12151e; overflow: hidden; box-shadow: 0 8px 30px rgba(0,0,0,0.5);">
                    <div style="background-color: #0a0c10; padding: 25px; text-align: center; border-bottom: 1px solid rgba(255, 255, 255, 0.06);">
                        <h1 style="margin: 0; font-size: 24px; color: #ffffff; font-weight: bold; letter-spacing: -0.5px;">Indrajit<span style="color: #7a52f4;">Ghosh</span> Admin</h1>
                    </div>
                    <div style="padding: 35px; color: #a4abbd;">
                        <h2 style="color: #ffffff; margin-top: 0; font-size: 20px;">Administrator Security Verification</h2>
                        <p style="font-size: 15px;">A security code request was generated to **{action}** the administration dashboard. Enter this code to authenticate:</p>
                        
                        <div style="background: rgba(122, 82, 244, 0.08); border: 1px solid rgba(122, 82, 244, 0.25); padding: 20px; text-align: center; margin: 30px 0; border-radius: 8px;">
                            <span style="font-size: 36px; font-weight: 800; letter-spacing: 6px; color: #7a52f4; font-family: monospace; display: block;">{otp}</span>
                        </div>
                        
                        <p style="font-size: 13px; color: #6f768a;">This verification code is strictly valid for <b>10 minutes</b>. If you did not request this code, immediately audit your system configuration security.</p>
                    </div>
                    <div style="background-color: #06070a; padding: 20px; text-align: center; font-size: 12px; color: #6f768a; border-top: 1px solid rgba(255, 255, 255, 0.04);">
                        Admin Security Subsystem
                    </div>
                </div>
            </body>
        </html>
        """
        body_text = f"Admin Security Alert:\n\nYour One-Time Password (OTP) to {action} the portal is: {otp}\n\nThis code is valid for 10 minutes."
        return cls.send_email(email, subject, body_html=body_html, body_text=body_text)

    @classmethod
    def send_project_notification(cls, project):
        """Sends a notification email to the admin when a new project is submitted."""
        recipient = current_app.config.get('CONTACT_RECIPIENT')
        subject = f"[New Project Submission] {project.title}"
        body_html = f"""
        <html>
            <body style="font-family: 'Outfit', 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #e4e6eb; background-color: #0a0c10; padding: 30px;">
                <div style="max-width: 600px; margin: 0 auto; border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 12px; background-color: #12151e; overflow: hidden; box-shadow: 0 8px 30px rgba(0,0,0,0.5);">
                    <div style="background-color: #0a0c10; padding: 25px; border-bottom: 1px solid rgba(255, 255, 255, 0.06);">
                        <h1 style="margin: 0; font-size: 22px; color: #ffffff; font-weight: bold;">New Project Inquiry</h1>
                    </div>
                    <div style="padding: 35px; color: #a4abbd;">
                        <p style="font-size: 15px; color: #ffffff;">A client has submitted a new custom software request.</p>
                        
                        <table style="width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 14px; color: #a4abbd;">
                            <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.06);">
                                <th style="text-align: left; padding: 10px 0; color: #ffffff; width: 30%;">Client Name</th>
                                <td style="padding: 10px 0;">{project.customer.name}</td>
                            </tr>
                            <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.06);">
                                <th style="text-align: left; padding: 10px 0; color: #ffffff;">Client Email</th>
                                <td style="padding: 10px 0;">{project.customer.email}</td>
                            </tr>
                            <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.06);">
                                <th style="text-align: left; padding: 10px 0; color: #ffffff;">Project Title</th>
                                <td style="padding: 10px 0; font-weight: bold; color: #00e5ff;">{project.title}</td>
                            </tr>
                            <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.06);">
                                <th style="text-align: left; padding: 10px 0; color: #ffffff;">Submitted At</th>
                                <td style="padding: 10px 0;">{project.created_at.strftime('%Y-%m-%d %H:%M:%S UTC')}</td>
                            </tr>
                        </table>
                        
                        <h3 style="color: #ffffff; font-size: 16px; margin-top: 30px; margin-bottom: 10px;">Project Description:</h3>
                        <div style="background: #0a0c10; border-left: 4px solid #7a52f4; padding: 15px; border-radius: 4px; color: #e4e6eb; white-space: pre-wrap; font-size: 14px; font-family: monospace;">
{project.description}
                        </div>
                        
                        <p style="margin-top: 30px; font-size: 14px;">
                            Log in to the Admin Dashboard to review the submission, assign quotations, or communicate with the customer.
                        </p>
                    </div>
                    <div style="background-color: #06070a; padding: 20px; text-align: center; font-size: 12px; color: #6f768a; border-top: 1px solid rgba(255, 255, 255, 0.04);">
                        Indrajit Ghosh Portfolio Automation
                    </div>
                </div>
            </body>
        </html>
        """
        body_text = f"New Project Inquiry:\n\nClient Name: {project.customer.name}\nClient Email: {project.customer.email}\nProject Title: {project.title}\n\nDescription:\n{project.description}"
        return cls.send_email(recipient, subject, body_html=body_html, body_text=body_text)
