# -*- coding: utf-8 -*-
"""
Enterprise Email Service for PLANTIQ Smart Agriculture Platform.
Utilizes Resend REST API (primary) with SMTP SSL port 465 fallback.
All emails are styled in high-vibrancy website brand colors:
- Vibrant Emerald Green (#059669 / #10B981)
- Rich Lavender Purple (#7C3AED / #A68BC7)
Emails are ultra-concise, elegant, high-contrast, and free of fluff.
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
    def send_verification_email(cls, to_email, name, otp_code):
        """
        Ultra-concise OTP verification email with clear, high-contrast Emerald Green & Lavender branding.
        """
        subject = f"PLANTIQ | رمز التحقق: {otp_code}"
        html = f"""
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1.0">
          <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #F8FAF8; margin: 0; padding: 24px 12px; color: #0F172A; }}
            .card {{ max-width: 440px; margin: 0 auto; background: #FFFFFF; border: 1.5px solid #E2E8F0; border-radius: 18px; overflow: hidden; box-shadow: 0 10px 25px -5px rgba(5, 150, 105, 0.1), 0 8px 10px -6px rgba(124, 58, 237, 0.08); }}
            .header {{ background: linear-gradient(135deg, #059669 0%, #10B981 40%, #7C3AED 100%); padding: 24px 20px; text-align: center; color: #FFFFFF; }}
            .brand {{ font-size: 26px; font-weight: 900; letter-spacing: 0.5px; margin: 0; text-shadow: 0 2px 4px rgba(0,0,0,0.15); }}
            .brand span {{ color: #F5F3FF; }}
            .sub {{ font-size: 12px; color: #ECFDF5; margin-top: 4px; font-weight: 500; }}
            .body {{ padding: 26px 22px; direction: rtl; text-align: right; }}
            .greeting {{ font-size: 16px; font-weight: 800; color: #0F172A; margin-bottom: 6px; }}
            .text {{ font-size: 13.5px; color: #334155; margin: 0 0 16px 0; }}
            .otp-box {{ background: linear-gradient(135deg, #ECFDF5 0%, #F5F3FF 100%); border: 2px dashed #059669; border-radius: 14px; padding: 18px; text-align: center; margin: 18px 0; }}
            .code {{ font-family: 'Courier New', Courier, monospace; font-size: 36px; font-weight: 900; letter-spacing: 8px; color: #065F46; text-shadow: 0 1px 2px rgba(6,95,70,0.15); }}
            .note {{ font-size: 12px; font-weight: 600; color: #6D28D9; margin-top: 6px; }}
            .footer {{ background: #F8FAFC; padding: 14px 20px; text-align: center; font-size: 11.5px; color: #64748B; border-top: 1.5px solid #E2E8F0; font-weight: 500; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="header">
              <div class="brand">PLANT<span>IQ</span></div>
              <div class="sub">منصة الزراعة الذكية • Smart Agriculture</div>
            </div>
            <div class="body">
              <div class="greeting">مرحباً {name}،</div>
              <p class="text">رمز التحقق لتفعيل حسابك في منصة <strong>PLANTIQ</strong> هو:</p>
              
              <div class="otp-box">
                <div class="code">{otp_code}</div>
                <div class="note">صلاحية الرمز 15 دقيقة فقط • Valid for 15 minutes</div>
              </div>
            </div>
            <div class="footer">
              <strong style="color: #059669;">PLANTIQ</strong> • جامعة جازان • كلية علوم الحاسب وتقنية المعلومات
            </div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)

    @classmethod
    def send_welcome_email(cls, to_email, name):
        """
        Beautiful, arranged, concise Welcome Email sent AFTER successful account verification.
        Features vibrant Emerald Green (#059669 / #10B981) and Lavender Purple (#7C3AED / #A68BC7).
        """
        subject = f"PLANTIQ | مرحباً بك في بلانت آي كيو - تم تفعيل حسابك 🌱"
        html = f"""
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1.0">
          <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #F8FAF8; margin: 0; padding: 24px 12px; color: #0F172A; }}
            .card {{ max-width: 520px; margin: 0 auto; background: #FFFFFF; border: 1.5px solid #E2E8F0; border-radius: 18px; overflow: hidden; box-shadow: 0 10px 25px -5px rgba(5, 150, 105, 0.12), 0 8px 10px -6px rgba(124, 58, 237, 0.1); }}
            .header {{ background: linear-gradient(135deg, #059669 0%, #10B981 35%, #8B5CF6 75%, #7C3AED 100%); padding: 28px 24px; text-align: center; color: #FFFFFF; }}
            .brand {{ font-size: 28px; font-weight: 900; letter-spacing: 0.5px; margin: 0; text-shadow: 0 2px 4px rgba(0,0,0,0.18); }}
            .brand span {{ color: #F5F3FF; }}
            .sub {{ font-size: 12.5px; color: #ECFDF5; margin-top: 6px; font-weight: 600; text-shadow: 0 1px 2px rgba(0,0,0,0.1); }}
            .body {{ padding: 28px 24px; direction: rtl; text-align: right; }}
            .badge {{ display: inline-block; background: #ECFDF5; color: #047857; border: 1.5px solid #10B981; font-size: 12.5px; font-weight: 800; padding: 5px 14px; border-radius: 9999px; margin-bottom: 14px; }}
            .title {{ font-size: 19px; font-weight: 800; color: #0F172A; margin-bottom: 10px; }}
            .text {{ font-size: 14px; line-height: 1.65; color: #334155; margin: 0 0 18px 0; }}
            .pills-grid {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 18px 0; }}
            .pill-green {{ background: #ECFDF5; border: 1.5px solid #10B981; color: #065F46; font-size: 12px; font-weight: 700; padding: 6px 12px; border-radius: 20px; }}
            .pill-purple {{ background: #F5F3FF; border: 1.5px solid #A68BC7; color: #5B21B6; font-size: 12px; font-weight: 700; padding: 6px 12px; border-radius: 20px; }}
            .btn {{ display: block; width: 100%; box-sizing: border-box; text-align: center; background: linear-gradient(135deg, #059669 0%, #7C3AED 100%); color: #FFFFFF !important; font-size: 14px; font-weight: 800; padding: 13px 20px; border-radius: 12px; text-decoration: none; margin-top: 20px; box-shadow: 0 4px 14px rgba(5, 150, 105, 0.3); }}
            .footer {{ background: #F8FAFC; padding: 18px 20px; text-align: center; font-size: 11.5px; color: #64748B; border-top: 1.5px solid #E2E8F0; line-height: 1.6; font-weight: 500; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="header">
              <div class="brand">PLANT<span>IQ</span></div>
              <div class="sub">منصة الزراعة الذكية وإنترنت الأشياء • Smart Agriculture</div>
            </div>

            <div class="body">
              <span class="badge">✓ تم تفعيل الحساب بنجاح</span>
              <div class="title">أهلاً بك في PLANTIQ، {name}! 🌱</div>
              <p class="text">
                يسعدنا انضمامك. أصبح حسابك نشطاً وجاهزاً الآن للاستفادة من حلول الذكاء الاصطناعي وإنترنت الأشياء لمراقبة محاصيلك وإدارة مزرعتك بكفاءة عالية.
              </p>

              <div class="pills-grid">
                <span class="pill-green">🌱 رطوبة وحرارة التربة</span>
                <span class="pill-purple">🔬 فحص أمراض الأوراق</span>
                <span class="pill-purple">🛡️ المكافحة الصوتية للآفات</span>
                <span class="pill-green">💧 الري الآلي الذكي</span>
              </div>

              <a href="http://localhost:5000/#/dashboard" class="btn">الانتقال إلى لوحة التحكم ←</a>
            </div>

            <div class="footer">
              <strong style="color: #059669;">مشروع PLANTIQ</strong> • جامعة جازان • كلية علوم الحاسب وتقنية المعلومات<br>
              إشراف: أ.د. علاء إبراهيم السوري • © 2026
            </div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)

    @classmethod
    def send_password_reset_email(cls, to_email, username, reset_code):
        """Vibrant Lavender Purple & Indigo security password reset OTP email."""
        subject = f"PLANTIQ Security | رمز استعادة كلمة المرور: {reset_code}"
        html = f"""
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #F8FAF8; margin: 0; padding: 24px 12px; color: #0F172A; }}
            .card {{ max-width: 440px; margin: 0 auto; background: #FFFFFF; border: 1.5px solid #E2E8F0; border-radius: 18px; overflow: hidden; box-shadow: 0 10px 25px -5px rgba(124, 58, 237, 0.12); }}
            .header {{ background: linear-gradient(135deg, #1E1B4B 0%, #4338CA 50%, #7C3AED 100%); padding: 22px 20px; text-align: center; color: #FFFFFF; font-size: 22px; font-weight: 900; }}
            .header span {{ color: #C8B6E2; }}
            .body {{ padding: 24px 20px; direction: rtl; text-align: right; }}
            .otp-box {{ background: linear-gradient(135deg, #F5F3FF 0%, #EEF2FF 100%); border: 2px dashed #7C3AED; border-radius: 14px; padding: 18px; text-align: center; margin: 16px 0; }}
            .code {{ font-family: 'Courier New', monospace; font-size: 34px; font-weight: 900; letter-spacing: 8px; color: #4338CA; }}
            .footer {{ background: #F8FAFC; padding: 14px; text-align: center; font-size: 11.5px; color: #64748B; border-top: 1.5px solid #E2E8F0; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="header">PLANT<span>IQ</span> Security</div>
            <div class="body">
              <div style="font-size: 15.5px; font-weight: 800; color: #0F172A; margin-bottom: 6px;">مرحباً {username}،</div>
              <p style="font-size: 13.5px; color: #334155; margin: 0;">رمز التحقق لإعادة تعيين كلمة المرور لحسابك هو:</p>
              <div class="otp-box">
                <div class="code">{reset_code}</div>
                <div style="font-size: 11.5px; font-weight: 600; color: #6D28D9; margin-top: 6px;">صالح لمدة 15 دقيقة • إذا لم تطلب ذلك، يُرجى تجاهل الرسالة</div>
              </div>
            </div>
            <div class="footer"><strong style="color: #7C3AED;">PLANTIQ Security</strong> • جامعة جازان</div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)

    @classmethod
    def send_critical_alert_email(cls, to_email, alert_title, alert_desc, severity="CRITICAL", location="Zone A"):
        """Concise urgent farm warning alert email with high-contrast alert styling."""
        subject = f"[PLANTIQ {severity}] {alert_title} - {location}"
        color = "#DC2626" if severity == "CRITICAL" else "#D97706"
        html = f"""
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #F8FAF8; margin: 0; padding: 24px 12px; color: #0F172A; }}
            .card {{ max-width: 460px; margin: 0 auto; background: #FFFFFF; border: 2px solid {color}; border-radius: 18px; overflow: hidden; }}
            .header {{ background: #0F172A; padding: 16px 20px; color: #FFFFFF; display: flex; justify-content: space-between; align-items: center; border-bottom: 3px solid {color}; }}
            .badge {{ background: {color}; color: #FFFFFF; font-size: 11px; font-weight: 800; padding: 4px 10px; border-radius: 9999px; }}
            .body {{ padding: 22px 20px; direction: rtl; text-align: right; }}
            .desc {{ font-size: 13.5px; color: #1E293B; line-height: 1.55; background: #F8FAFC; padding: 14px; border-radius: 10px; border-inline-start: 4px solid {color}; margin: 12px 0; }}
            .footer {{ background: #F8FAFC; padding: 12px; text-align: center; font-size: 11px; color: #64748B; border-top: 1.5px solid #E2E8F0; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="header">
              <span class="badge">{severity}</span>
              <span style="font-size: 12.5px; color: #E2E8F0; font-weight: 600;">{location} • PLANTIQ</span>
            </div>
            <div class="body">
              <div style="font-size: 16px; font-weight: 800; color: #0F172A;">{alert_title}</div>
              <div class="desc">{alert_desc}</div>
              <p style="font-size: 12.5px; color: #64748B; margin: 0;">يُرجى مراجعة لوحة تحكم PLANTIQ لاتخاذ الإجراء اللازم.</p>
            </div>
            <div class="footer">PLANTIQ Autonomous Sentinel • جامعة جازان</div>
          </div>
        </body>
        </html>
        """
        return cls.send_email(to_email, subject, html)
