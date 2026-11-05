# -*- coding: utf-8 -*-
"""
Enterprise Email Service for PLANTIQ Smart Agriculture Platform.
Utilizes Resend REST API (primary) with SMTP SSL port 465 fallback.
All emails are styled in the Lavender Botanical Light Mode theme (#A8B59A)
and branded exclusively under PLANTIQ.
Emails are concise, elegant, and free of fluff.
"""

import smtplib
import requests
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from backend.config import Config

class EmailService:
    """Enterprise Email Dispatcher for PLANTIQ."""

    @classmethod
    def send_email(cls, to_email, subject, html_content, text_content=None, attachments=None):
        """
        Sends email via Resend REST API with optional attachments. Falls back to SMTP SSL if HTTP fails.
        Returns {'success': True, 'id': message_id} or {'success': False, 'error': ...}
        """
        if not to_email:
            return {'success': False, 'error': 'Recipient email is required.'}

        # 1. Primary: Resend REST API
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
                'text': text_content or 'PLANTIQ Smart Agriculture System'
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
    def send_welcome_email(cls, to_email, name, otp_code=None):
        """
        Concise, elegant Welcome & Activation Email for newly registered accounts.
        """
        subject = f"PLANTIQ | مرحباً بك في بلانت آي كيو"
        if otp_code:
            subject += f" (رمز التحقق: {otp_code})"

        otp_html = ""
        if otp_code:
            otp_html = f"""
            <div style="background-color: #F4F7F4; border: 1.5px dashed #A8B59A; border-radius: 12px; padding: 18px; text-align: center; margin: 20px 0;">
              <div style="font-size: 12px; font-weight: 700; color: #4A6350; letter-spacing: 0.5px;">رمز تفعيل الحساب (OTP)</div>
              <div style="font-family: 'Courier New', Courier, monospace; font-size: 34px; font-weight: 800; letter-spacing: 8px; color: #1E3324; margin: 8px 0;">{otp_code}</div>
              <div style="font-size: 11.5px; color: #6B7C6E;">ينتهي الرمز خلال 15 دقيقة • Valid for 15 minutes</div>
            </div>
            """

        html = f"""
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1.0">
          <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #F8FAF8; margin: 0; padding: 24px 12px; color: #1F2937; }}
            .card {{ max-width: 520px; margin: 0 auto; background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 16px rgba(0,0,0,0.04); }}
            .header {{ background: #24382B; padding: 24px 20px; text-align: center; color: #FFFFFF; }}
            .brand {{ font-size: 26px; font-weight: 800; letter-spacing: 0.5px; margin: 0; }}
            .brand span {{ color: #A8B59A; }}
            .sub {{ font-size: 12px; color: #D1DCD3; margin-top: 4px; }}
            .body {{ padding: 28px 24px; direction: rtl; text-align: right; }}
            .title {{ font-size: 18px; font-weight: 700; color: #1F2937; margin-bottom: 10px; }}
            .text {{ font-size: 14px; line-height: 1.6; color: #4B5563; margin: 0 0 16px 0; }}
            .pills {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 18px 0; background: #FAFCFA; padding: 12px; border-radius: 10px; border: 1px solid #EDF2EE; font-size: 12px; color: #374151; }}
            .pill {{ background: #FFFFFF; border: 1px solid #D5E0D7; padding: 4px 10px; border-radius: 20px; }}
            .footer {{ background: #F9FAFB; padding: 18px 20px; text-align: center; font-size: 11px; color: #6B7280; border-top: 1px solid #E5E7EB; line-height: 1.6; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="header">
              <div class="brand">PLANT<span>IQ</span></div>
              <div class="sub">منصة الزراعة الذكية وإنترنت الأشياء • Smart Agriculture</div>
            </div>

            <div class="body">
              <div class="title">أهلاً بك في PLANTIQ، {name}! 🌱</div>
              <p class="text">
                يسعدنا انضمامك. تم إنشاء حسابك بنجاح، ويمكنك الآن الاستفادة من حلول الذكاء الاصطناعي وإنترنت الأشياء لمراقبة محاصيلك وإدارة مزرعتك الذكية.
              </p>

              {otp_html}

              <div class="pills">
                <span class="pill">🌱 رطوبة وحرارة التربة</span>
                <span class="pill">🔬 فحص أمراض الأوراق</span>
                <span class="pill">🛡️ المكافحة الصوتية للآفات</span>
                <span class="pill">💧 الري الآلي الذكي</span>
              </div>
            </div>

            <div class="footer">
              <strong>مشروع PLANTIQ</strong> • جامعة جازان • كلية علوم الحاسب وتقنية المعلومات<br>
              إشراف: أ.د. علاء إبراهيم السوري • © 2026
            </div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)

    @classmethod
    def send_verification_email(cls, to_email, username, otp_code):
        """Concise OTP verification email."""
        subject = f"PLANTIQ | رمز التحقق: {otp_code}"
        html = f"""
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #F8FAF8; margin: 0; padding: 24px 12px; color: #1F2937; }}
            .card {{ max-width: 480px; margin: 0 auto; background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 16px; overflow: hidden; }}
            .header {{ background: #24382B; padding: 20px; text-align: center; color: #FFFFFF; font-size: 24px; font-weight: 800; }}
            .header span {{ color: #A8B59A; }}
            .body {{ padding: 24px 20px; direction: rtl; text-align: right; }}
            .otp-box {{ background-color: #F4F7F4; border: 1.5px dashed #A8B59A; border-radius: 12px; padding: 16px; text-align: center; margin: 18px 0; }}
            .code {{ font-family: 'Courier New', monospace; font-size: 32px; font-weight: 800; letter-spacing: 8px; color: #1E3324; }}
            .footer {{ background: #F9FAFB; padding: 14px; text-align: center; font-size: 11px; color: #6B7280; border-top: 1px solid #E5E7EB; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="header">PLANT<span>IQ</span></div>
            <div class="body">
              <div style="font-size: 16px; font-weight: 700; margin-bottom: 8px;">مرحباً {username}،</div>
              <p style="font-size: 13.5px; color: #4B5563; margin: 0;">رمز التحقق لتفعيل حسابك في منصة <strong>PLANTIQ</strong> هو:</p>
              <div class="otp-box">
                <div class="code">{otp_code}</div>
                <div style="font-size: 11px; color: #6B7C6E; margin-top: 6px;">ينتهي الرمز خلال 15 دقيقة</div>
              </div>
            </div>
            <div class="footer">PLANTIQ • جامعة جازان • كلية علوم الحاسب وتقنية المعلومات</div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)

    @classmethod
    def send_account_activated_email(cls, to_email, username):
        """Concise account activation confirmation email."""
        subject = f"PLANTIQ | تم تفعيل حسابك بنجاح ✓"
        html = f"""
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #F8FAF8; margin: 0; padding: 24px 12px; color: #1F2937; }}
            .card {{ max-width: 480px; margin: 0 auto; background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 16px; overflow: hidden; }}
            .header {{ background: #24382B; padding: 20px; text-align: center; color: #FFFFFF; font-size: 24px; font-weight: 800; }}
            .header span {{ color: #A8B59A; }}
            .body {{ padding: 24px 20px; direction: rtl; text-align: right; }}
            .badge {{ display: inline-block; background: #DEF7EC; color: #03543F; font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 9999px; margin-bottom: 12px; }}
            .footer {{ background: #F9FAFB; padding: 14px; text-align: center; font-size: 11px; color: #6B7280; border-top: 1px solid #E5E7EB; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="header">PLANT<span>IQ</span></div>
            <div class="body">
              <span class="badge">✓ تم تفعيل الحساب</span>
              <div style="font-size: 17px; font-weight: 700; margin-bottom: 8px;">مرحباً {username}،</div>
              <p style="font-size: 13.5px; line-height: 1.6; color: #4B5563; margin: 0 0 16px 0;">
                تم تفعيل حسابك في منصة <strong>PLANTIQ</strong> بنجاح. يمكنك الآن تسجيل الدخول والبدء في متابعة القراءات الحية وإدارة مزرعتك.
              </p>
            </div>
            <div class="footer">PLANTIQ • جامعة جازان • كلية علوم الحاسب وتقنية المعلومات</div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)

    @classmethod
    def send_password_reset_email(cls, to_email, username, reset_code):
        """Concise password reset OTP email."""
        subject = f"PLANTIQ Security | رمز استعادة كلمة المرور: {reset_code}"
        html = f"""
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #F8FAF8; margin: 0; padding: 24px 12px; color: #1F2937; }}
            .card {{ max-width: 480px; margin: 0 auto; background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 16px; overflow: hidden; }}
            .header {{ background: #1F2937; padding: 20px; text-align: center; color: #FFFFFF; font-size: 22px; font-weight: 800; }}
            .header span {{ color: #A8B59A; }}
            .body {{ padding: 24px 20px; direction: rtl; text-align: right; }}
            .otp-box {{ background-color: #F8FAFC; border: 1.5px dashed #94A3B8; border-radius: 12px; padding: 16px; text-align: center; margin: 18px 0; }}
            .code {{ font-family: 'Courier New', monospace; font-size: 32px; font-weight: 800; letter-spacing: 8px; color: #0F172A; }}
            .footer {{ background: #F9FAFB; padding: 14px; text-align: center; font-size: 11px; color: #6B7280; border-top: 1px solid #E5E7EB; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="header">PLANT<span>IQ</span> Security</div>
            <div class="body">
              <div style="font-size: 16px; font-weight: 700; margin-bottom: 8px;">مرحباً {username}،</div>
              <p style="font-size: 13.5px; color: #4B5563; margin: 0;">تلقينا طلباً لإعادة تعيين كلمة المرور لحسابك في <strong>PLANTIQ</strong>. رمز التحقق هو:</p>
              <div class="otp-box">
                <div class="code">{reset_code}</div>
                <div style="font-size: 11px; color: #64748B; margin-top: 6px;">ينتهي الرمز خلال 15 دقيقة • إذا لم تطلب ذلك، يُرجى تجاهل الرسالة</div>
              </div>
            </div>
            <div class="footer">PLANTIQ Security • جامعة جازان</div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)

    @classmethod
    def send_critical_alert_email(cls, to_email, alert_title, alert_desc, severity="CRITICAL", location="Zone A"):
        """Concise urgent farm warning alert email."""
        subject = f"[PLANTIQ {severity}] {alert_title} - {location}"
        color = "#DC2626" if severity == "CRITICAL" else "#D97706"
        html = f"""
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #F8FAF8; margin: 0; padding: 24px 12px; color: #1F2937; }}
            .card {{ max-width: 480px; margin: 0 auto; background: #FFFFFF; border: 1.5px solid {color}; border-radius: 16px; overflow: hidden; }}
            .header {{ background: #1F2937; padding: 16px 20px; color: #FFFFFF; display: flex; justify-content: space-between; align-items: center; border-bottom: 3px solid {color}; }}
            .badge {{ background: {color}; color: #FFFFFF; font-size: 11px; font-weight: 800; padding: 3px 8px; border-radius: 9999px; }}
            .body {{ padding: 22px 20px; direction: rtl; text-align: right; }}
            .desc {{ font-size: 13.5px; color: #374151; line-height: 1.5; background: #F9FAFB; padding: 12px; border-radius: 8px; border-inline-start: 3px solid {color}; margin: 12px 0; }}
            .footer {{ background: #F9FAFB; padding: 12px; text-align: center; font-size: 11px; color: #6B7280; border-top: 1px solid #E5E7EB; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="header">
              <span class="badge">{severity}</span>
              <span style="font-size: 12px; color: #E5E7EB;">{location} • PLANTIQ</span>
            </div>
            <div class="body">
              <div style="font-size: 16px; font-weight: 700; color: #111827;">{alert_title}</div>
              <div class="desc">{alert_desc}</div>
              <p style="font-size: 12.5px; color: #6B7280; margin: 0;">يُرجى مراجعة لوحة تحكم PLANTIQ لاتخاذ الإجراء اللازم.</p>
            </div>
            <div class="footer">PLANTIQ Autonomous Sentinel • جامعة جازان</div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)
