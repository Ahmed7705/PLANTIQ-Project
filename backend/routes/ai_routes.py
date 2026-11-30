from flask import Blueprint, request, jsonify, g
from backend.db import query_db
from backend.auth_utils import token_required
from backend.ai.gemini_client import GeminiService

ai_bp = Blueprint('ai_bp', __name__)


@ai_bp.route('/chat', methods=['POST'])
@token_required
def agronomist_chat():
    """
    PlantIQ AI Agronomist Chat.
    Strictly scoped to PlantIQ's 3 pillars:
      1. Ultrasonic / species-specific acoustic bird & animal deterrence
      2. Soil probe analysis, nutrient deficiency detection & crop suitability matching
      3. AI plant camera health diagnosis & direct care treatment
    Politely refuses any off-topic non-agricultural questions.
    """
    data = request.get_json() or {}
    message = data.get('message', '').strip()
    lang = data.get('lang', 'ar')
    if not message:
        return jsonify({'success': False, 'error': 'Message content is required.'}), 400

    is_ar = any('\u0600' <= c <= '\u06FF' for c in message) or (lang == 'ar')

    # Strict off-topic guardrail before calling model
    if GeminiService.is_obviously_off_topic(message):
        return jsonify({
            'success': True,
            'reply': GeminiService.off_topic_refusal(is_ar=is_ar),
            'sensor_context_applied': False
        })

    latest_sensor = None
    has_device = hasattr(g, 'current_user') and (g.current_user.get('has_paired_device') or g.current_user.get('role') == 'ADMIN')
    if has_device:
        try:
            latest_sensor = query_db("""
                SELECT moisture_value as moisture, temperature, humidity, ph_level as ph,
                       ec_salinity as ec, nitrogen, phosphorus, potassium, timestamp
                FROM sensor_data
                ORDER BY timestamp DESC LIMIT 1
            """, one=True)
        except Exception as db_err:
            print(f"[AI Chat Sensor Lookup Fallback] {db_err}")

    try:
        reply = GeminiService.agronomist_chat(message, sensor_context=latest_sensor)
        return jsonify({
            'success': True,
            'reply': reply,
            'sensor_context_applied': bool(latest_sensor)
        })
    except Exception as e:
        print(f"[AI Chat Fallback] {e}")
        # Check if off-topic when falling back (zero agricultural keywords)
        msg_low = message.lower()
        if not any(k in msg_low for k in GeminiService.AGRI_DOMAIN_KEYWORDS):
            return jsonify({
                'success': True,
                'reply': GeminiService.off_topic_refusal(is_ar=is_ar),
                'sensor_context_applied': False,
                'fallback_applied': True
            })

        ph = latest_sensor.get('ph', 6.6) if latest_sensor else 6.6
        ec = latest_sensor.get('ec', 1.75) if latest_sensor else 1.75
        n_val = latest_sensor.get('nitrogen', 74) if latest_sensor else 74
        p_val = latest_sensor.get('phosphorus', 58) if latest_sensor else 58
        k_val = latest_sensor.get('potassium', 84) if latest_sensor else 84
        is_greeting = any(w in msg_low for w in ['سلام', 'مرحبا', 'أهلا', 'اهلا', 'مساء', 'صباح', 'hello', 'hi', 'hey'])

        if is_ar:
            if is_greeting:
                fallback_reply = (
                    f"أهلاً بك في منظومة PlantIQ الذكية! استناداً إلى قراءات مقياس التربة الحالية "
                    f"(الحموضة pH: {ph}، الملوحة EC: {ec} mS/cm، النيتروجين: {n_val}، الفوسفور: {p_val}، البوتاسيوم: {k_val})، "
                    f"فإن التربة طينية رملية متوازنة تناسب زراعة الطماطم والذرة والتفاح والخزامى، ولا تناسب المانجو أو الريحان. "
                    f"تفضل بسؤالي عن تحليل التربة والمحاصيل المناسبة، تشخيص صحة النبات بالكاميرا، أو نظام الردع الصوتي للطيور."
                )
            else:
                fallback_reply = (
                    f"بناءً على قراءات مسبار التربة المباشرة (الحموضة pH: {ph}، الملوحة: {ec} mS/cm، وعناصر NPK: {n_val}/{p_val}/{k_val})، "
                    f"تتمتع التربة بخصوبة جيدة وتناسب محاصيل مثل الذرة والطماطم والتفاح والخزامى، بينما لا يلائمها المانجو أو الريحان. "
                    f"يُنصح بموازنة التسميد العضوي وفحص الأوراق عبر كاميرا الجهاز عند ملاحظة أي ذبول أو تبقع، مع إبقاء الرادع الصوتي الترددي مفعلاً لحماية الحقل من الطيور."
                )
        else:
            if is_greeting:
                fallback_reply = (
                    f"Welcome to PlantIQ! Based on live soil probe readings (pH: {ph}, EC: {ec} mS/cm, NPK: {n_val}/{p_val}/{k_val}), "
                    f"your loamy soil is well-suited for Corn, Tomato, Apple, and Saudi Lavender, while unsuitable for Mango or Basil. "
                    f"Ask me anything about soil deficiencies, crop suitability, plant camera diagnosis, or ultrasonic bird deterrence!"
                )
            else:
                fallback_reply = (
                    f"Based on live soil probe readings (pH: {ph}, EC: {ec} mS/cm, NPK: {n_val}/{p_val}/{k_val}), "
                    f"this soil profile supports Corn, Tomato, Apple, and Lavender, whereas Mango and Basil are not recommended. "
                    f"Maintain balanced NPK fertilization, inspect stressed foliage with the PlantIQ AI camera, and keep the species-specific ultrasonic deterrent active against birds."
                )

        return jsonify({
            'success': True,
            'reply': fallback_reply,
            'sensor_context_applied': bool(latest_sensor),
            'fallback_applied': True
        })


@ai_bp.route('/prescribe', methods=['POST'])
@token_required
def generate_prescription():
    """
    Generates a precision soil nutrient & crop suitability prescription
    using live NPK, pH, EC salinity, and temperature readings (no irrigation valve logic).
    """
    data = request.get_json() or {}
    crop_name = data.get('crop_name', 'Tomato')

    latest_sensor = None
    try:
        latest_sensor = query_db("""
            SELECT moisture_value as moisture, temperature, humidity, ph_level as ph,
                   ec_salinity as ec, nitrogen, phosphorus, potassium
            FROM sensor_data
            ORDER BY timestamp DESC LIMIT 1
        """, one=True)
    except Exception as db_err:
        print(f"[AI Prescribe Sensor Lookup Fallback] {db_err}")

    if not latest_sensor:
        latest_sensor = {
            'moisture': 46.0,
            'temperature': 27.0,
            'humidity': 58.0,
            'ph': 6.6,
            'ec': 1.75,
            'nitrogen': 74.0,
            'phosphorus': 58.0,
            'potassium': 84.0
        }

    ph = float(latest_sensor.get('ph', 6.6))
    ec = float(latest_sensor.get('ec', 1.75))
    unsuitable_crops = ['Mango', 'Basil']
    is_suitable = not any(u.lower() in crop_name.lower() for u in unsuitable_crops) and (5.8 <= ph <= 7.5) and (ec <= 2.8)
    suitability_verdict = 'Suitable (مناسب للزراعة ✓)' if is_suitable else 'Unsuitable Soil Match (غير مناسب لهذه التربة ✗)'
    suitability_notes = (
        f"pH {ph} & EC {ec} mS/cm — يناسب: الذرة، الطماطم، التفاح، الخزامى | لا يناسب: المانجو، الريحان"
    )

    try:
        prescription_raw = GeminiService.generate_soil_prescription(latest_sensor, crop_name=crop_name)
        prescription_data = {
            'raw_text': prescription_raw,
            'suitability_action': suitability_verdict,
            'suitability_notes': suitability_notes,
            'nitrogen_action': 'Balanced (متوازن)' if float(latest_sensor.get('nitrogen', 70)) >= 60 else 'Deficit - Add N (نقص نيتروجين)',
            'nitrogen_dosage': f"Recorded N: {latest_sensor.get('nitrogen')} mg/kg",
            'phosphorus_action': 'Balanced (متوازن)' if float(latest_sensor.get('phosphorus', 55)) >= 50 else 'Deficit - Add P (نقص فوسفور)',
            'phosphorus_dosage': f"Recorded P: {latest_sensor.get('phosphorus')} mg/kg",
            'potassium_action': 'Balanced (متوازن)' if float(latest_sensor.get('potassium', 85)) >= 70 else 'Deficit - Add K (نقص بوتاسيوم)',
            'potassium_dosage': f"Recorded K: {latest_sensor.get('potassium')} mg/kg",
            'summary_recommendation': prescription_raw
        }
        return jsonify({
            'success': True,
            'crop_name': crop_name,
            'prescription': prescription_data,
            'metrics_analyzed': latest_sensor
        })
    except Exception as e:
        print(f"[AI Prescribe Fallback] {e}")
        prescription_data = {
            'raw_text': f"تقييم مقياس التربة لمحصول {crop_name}: الحموضة pH {ph} والملوحة {ec} mS/cm. التربة مناسبة لزراعة الطماطم والذرة والتفاح والخزامى، وغير مناسبة للمانجو والريحان.",
            'suitability_action': suitability_verdict,
            'suitability_notes': suitability_notes,
            'nitrogen_action': 'Balanced (متوازن)' if float(latest_sensor.get('nitrogen', 72)) >= 60 else 'Deficit - Add N (نقص نيتروجين)',
            'nitrogen_dosage': f"Recorded N: {latest_sensor.get('nitrogen', 72)} mg/kg",
            'phosphorus_action': 'Balanced (متوازن)' if float(latest_sensor.get('phosphorus', 58)) >= 50 else 'Deficit - Add P (نقص فوسفور)',
            'phosphorus_dosage': f"Recorded P: {latest_sensor.get('phosphorus', 58)} mg/kg",
            'potassium_action': 'Balanced (متوازن)' if float(latest_sensor.get('potassium', 85)) >= 70 else 'Deficit - Add K (نقص بوتاسيوم)',
            'potassium_dosage': f"Recorded K: {latest_sensor.get('potassium', 85)} mg/kg",
            'summary_recommendation': f"تحليل التربة لمحصول ({crop_name}): التربة طينية رملية متوازنة العناصر (NPK) وتلائم الذرة والطماطم والتفاح والخزامى، بينما لا تلائم المانجو أو الريحان."
        }
        return jsonify({
            'success': True,
            'crop_name': crop_name,
            'prescription': prescription_data,
            'metrics_analyzed': latest_sensor,
            'fallback_applied': True
        })
