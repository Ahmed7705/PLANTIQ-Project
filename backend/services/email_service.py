import smtplib
import requests
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from backend.config import Config

class EmailService:
    """
    Enterprise Email Service for PLANTIQ Smart Agriculture Platform.
    Utilizes Resend REST API (primary) with SMTP SSL port 465 fallback.
    """

    @classmethod
    def send_email(cls, to_email, subject, html_content, text_content=None, attachments=None):
        """
        Sends email via Resend REST API with optional base64 attachments. Falls back to SMTP SSL if HTTP fails.
        Returns {'success': True, 'id': message_id} or {'success': False, 'error': ...}
        """
        if not to_email:
            return {'success': False, 'error': 'Recipient email is required.'}

        # 1. Primary: Resend REST API (fastest, JSON HTTP)
        try:
            url = 'https://api.resend.com/emails'
            headers = {
                'Authorization': f'Bearer {Config.RESEND_API_KEY}',
                'Content-Type': 'application/json'
            }
            payload = {
                'from': Config.SMTP_FROM,
                'to': [to_email] if isinstance(to_email, str) else to_email,
                'subject': subject,
                'html': html_content,
                'text': text_content or 'Please view this message in an HTML-capable email client.'
            }
            if attachments:
                payload['attachments'] = attachments

            res = requests.post(url, json=payload, headers=headers, timeout=20)
            if res.status_code in (200, 201):
                data = res.json()
                return {'success': True, 'id': data.get('id'), 'provider': 'resend_rest'}
            else:
                print(f"[EmailService] Resend REST error {res.status_code}: {res.text}. Trying SMTP...")
        except Exception as e:
            print(f"[EmailService] Resend REST exception: {e}. Trying SMTP...")

        # 2. Fallback: Resend SMTP SSL (Port 465)
        try:
            import base64
            from email.mime.base import MIMEBase
            from email import encoders

            msg = MIMEMultipart('mixed')
            msg['Subject'] = subject
            msg['From'] = Config.SMTP_FROM
            msg['To'] = to_email if isinstance(to_email, str) else ', '.join(to_email)

            alt_part = MIMEMultipart('alternative')
            if text_content:
                alt_part.attach(MIMEText(text_content, 'plain', 'utf-8'))
            alt_part.attach(MIMEText(html_content, 'html', 'utf-8'))
            msg.attach(alt_part)

            if attachments:
                for att in attachments:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(base64.b64decode(att['content']))
                    encoders.encode_base64(part)
                    part.add_header('Content-Disposition', f'attachment; filename="{att["filename"]}"')
                    msg.attach(part)

            with smtplib.SMTP_SSL(Config.SMTP_HOST, Config.SMTP_PORT, timeout=20) as server:
                server.login(Config.SMTP_USER, Config.SMTP_PASS)
                server.sendmail(Config.SMTP_FROM, [to_email] if isinstance(to_email, str) else to_email, msg.as_string())

            return {'success': True, 'provider': 'resend_smtp'}
        except Exception as smtp_err:
            print(f"[EmailService] SMTP fallback failed: {smtp_err}")
            return {'success': False, 'error': str(smtp_err)}

    @classmethod
    def send_verification_email(cls, to_email, username, otp_code):
        """Sends a bilingual HTML email with a 6-digit verification code."""
        subject = f"PlantIQ - Email Verification Code: {otp_code} | رمز التحقق"
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #0B0F19; margin: 0; padding: 24px; color: #E2E8F0; }}
            .container {{ max-width: 580px; margin: 0 auto; background: #111827; border: 1px solid rgba(52, 211, 153, 0.3); border-radius: 16px; overflow: hidden; box-shadow: 0 10px 40px rgba(0,0,0,0.5); }}
            .header {{ background: linear-gradient(135deg, #064E3B 0%, #065F46 100%); padding: 32px 24px; text-align: center; border-bottom: 2px solid #10B981; }}
            .brand {{ font-size: 28px; font-weight: 800; color: #FFFFFF; letter-spacing: -0.5px; }}
            .brand span {{ color: #34D399; }}
            .tagline {{ font-size: 13px; color: #A7F3D0; margin-top: 6px; letter-spacing: 0.5px; }}
            .content {{ padding: 36px 32px; }}
            .greeting {{ font-size: 18px; font-weight: 700; color: #FFFFFF; margin-bottom: 12px; }}
            .message {{ font-size: 14px; line-height: 1.6; color: #94A3B8; margin-bottom: 24px; }}
            .otp-box {{ background: #1E293B; border: 2px dashed #10B981; border-radius: 12px; padding: 20px; text-align: center; margin: 24px 0; }}
            .otp-code {{ font-family: 'Courier New', Courier, monospace; font-size: 36px; font-weight: 800; letter-spacing: 8px; color: #34D399; }}
            .otp-note {{ font-size: 12px; color: #64748B; margin-top: 8px; }}
            .arabic-section {{ margin-top: 24px; padding-top: 20px; border-top: 1px solid #1E293B; direction: rtl; text-align: right; }}
            .arabic-title {{ font-size: 16px; font-weight: 700; color: #FFFFFF; margin-bottom: 8px; }}
            .arabic-text {{ font-size: 13px; color: #94A3B8; line-height: 1.7; }}
            .footer {{ background: #0F172A; padding: 20px; text-align: center; font-size: 11px; color: #64748B; border-top: 1px solid #1E293B; }}
          </style>
        </head>
        <body>
          <div class="container">
            <div class="header">
              <div class="brand">Plant<span>IQ</span></div>
              <div class="tagline">Next-Generation AI System for Intelligent Agriculture</div>
            </div>
            <div class="content">
              <div class="greeting">Welcome to PlantIQ, {username}!</div>
              <p class="message">
                Thank you for joining our smart farming platform. To complete your registration and activate your account, please enter the following 6-digit verification code:
              </p>
              
              <div class="otp-box">
                <div class="otp-code">{otp_code}</div>
                <div class="otp-note">Valid for 10 minutes. Do not share this code with anyone.</div>
              </div>

              <div class="arabic-section">
                <div class="arabic-title">أهلاً بك في منصة بلانت آي كيو (PlantIQ)</div>
                <p class="arabic-text">
                  شكراً لتسجيلك في منصتنا الزراعية الذكية. لإكمال تفعيل حسابك، يُرجى استخدام رمز التحقق المكوّن من 6 أرقام أعلاه. ينتهي رمز التحقق خلال 10 دقائق.
                </p>
              </div>
            </div>
            <div class="footer">
              © 2026 PlantIQ – Jazan University • College of Engineering & Computer Sciences<br>
              Supervised by Dr. Ala Ibrahim Alsuri
            </div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)

    @classmethod
    def send_password_reset_email(cls, to_email, username, reset_code):
        """Sends a secure password reset email with 6-digit OTP code."""
        subject = f"PlantIQ - Password Reset Code: {reset_code} | استعادة كلمة المرور"
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #0B0F19; margin: 0; padding: 24px; color: #E2E8F0; }}
            .container {{ max-width: 580px; margin: 0 auto; background: #111827; border: 1px solid rgba(239, 68, 68, 0.3); border-radius: 16px; overflow: hidden; box-shadow: 0 10px 40px rgba(0,0,0,0.5); }}
            .header {{ background: linear-gradient(135deg, #7F1D1D 0%, #991B1B 100%); padding: 32px 24px; text-align: center; border-bottom: 2px solid #EF4444; }}
            .brand {{ font-size: 28px; font-weight: 800; color: #FFFFFF; letter-spacing: -0.5px; }}
            .brand span {{ color: #FCA5A5; }}
            .content {{ padding: 36px 32px; }}
            .greeting {{ font-size: 18px; font-weight: 700; color: #FFFFFF; margin-bottom: 12px; }}
            .message {{ font-size: 14px; line-height: 1.6; color: #94A3B8; margin-bottom: 24px; }}
            .otp-box {{ background: #1E293B; border: 2px dashed #EF4444; border-radius: 12px; padding: 20px; text-align: center; margin: 24px 0; }}
            .otp-code {{ font-family: 'Courier New', Courier, monospace; font-size: 36px; font-weight: 800; letter-spacing: 8px; color: #F87171; }}
            .otp-note {{ font-size: 12px; color: #94A3B8; margin-top: 8px; }}
            .arabic-section {{ margin-top: 24px; padding-top: 20px; border-top: 1px solid #1E293B; direction: rtl; text-align: right; }}
            .arabic-title {{ font-size: 16px; font-weight: 700; color: #FFFFFF; margin-bottom: 8px; }}
            .arabic-text {{ font-size: 13px; color: #94A3B8; line-height: 1.7; }}
            .footer {{ background: #0F172A; padding: 20px; text-align: center; font-size: 11px; color: #64748B; border-top: 1px solid #1E293B; }}
          </style>
        </head>
        <body>
          <div class="container">
            <div class="header">
              <div class="brand">Plant<span>IQ</span> Security</div>
            </div>
            <div class="content">
              <div class="greeting">Hello {username},</div>
              <p class="message">
                We received a request to reset the password for your PlantIQ account. Use the verification code below to set a new password:
              </p>
              
              <div class="otp-box">
                <div class="otp-code">{reset_code}</div>
                <div class="otp-note">Code expires in 15 minutes. If you did not request this, please ignore this email.</div>
              </div>

              <div class="arabic-section">
                <div class="arabic-title">طلب إعادة تعيين كلمة المرور</div>
                <p class="arabic-text">
                  تلقينا طلباً لإعادة ضبط كلمة المرور الخاصة بحسابك في بلانت آي كيو. استخدم الرمز أعلاه لتعيين كلمة مرور جديدة. صلاحية الرمز 15 دقيقة فقط. إذا لم تقم بطلب ذلك، يُرجى تجاهل هذه الرسالة.
                </p>
              </div>
            </div>
            <div class="footer">
              © 2026 PlantIQ – Jazan University • College of Engineering & Computer Sciences
            </div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)

    @classmethod
    def send_critical_alert_email(cls, to_email, alert_title, alert_desc, severity="CRITICAL", location="Zone A"):
        """Sends an instant urgent farm warning email to operators."""
        subject = f"[PLANTIQ {severity}] {alert_title} - {location}"
        color = "#EF4444" if severity == "CRITICAL" else "#F59E0B"
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #0B0F19; margin: 0; padding: 24px; color: #E2E8F0; }}
            .container {{ max-width: 580px; margin: 0 auto; background: #111827; border: 1px solid {color}; border-radius: 16px; overflow: hidden; }}
            .header {{ background: #1E293B; padding: 24px; border-bottom: 2px solid {color}; display: flex; justify-content: space-between; }}
            .content {{ padding: 32px 28px; }}
            .badge {{ display: inline-block; padding: 4px 12px; border-radius: 9999px; background: {color}; color: #FFFFFF; font-size: 12px; font-weight: 800; letter-spacing: 1px; }}
            .title {{ font-size: 20px; font-weight: 800; color: #FFFFFF; margin: 16px 0 10px 0; }}
            .desc {{ font-size: 14px; color: #CBD5E1; line-height: 1.6; background: #0F172A; padding: 16px; border-radius: 8px; border-left: 4px solid {color}; }}
            .footer {{ background: #0F172A; padding: 18px; text-align: center; font-size: 11px; color: #64748B; }}
          </style>
        </head>
        <body>
          <div class="container">
            <div class="header">
              <span class="badge">{severity} AGRONOMIC ALERT</span>
              <span style="color: #94A3B8; font-size: 12px;">Location: {location}</span>
            </div>
            <div class="content">
              <div class="title">{alert_title}</div>
              <div class="desc">{alert_desc}</div>
              <p style="margin-top: 20px; font-size: 13px; color: #94A3B8;">
                Please log in to your <a href="http://localhost:5000/#/alerts" style="color: #34D399; text-decoration: underline;">PlantIQ Dashboard</a> immediately to review active telemetry and take corrective action.
              </p>
            </div>
            <div class="footer">
              PLANTIQ Autonomous Agricultural Surveillance System • Real-Time Alert Dispatcher
            </div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)
