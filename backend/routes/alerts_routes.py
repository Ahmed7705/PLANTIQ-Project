from flask import Blueprint, request, jsonify, g
from backend.db import query_db, execute_db
from backend.auth_utils import token_required, log_audit_event

alerts_bp = Blueprint('alerts_bp', __name__)

@alerts_bp.route('', methods=['GET'])
@token_required
def list_alerts():
    """Returns alerts list with filtering and search."""
    severity = request.args.get('severity', 'ALL').upper()
    status = request.args.get('status', 'ALL').upper()
    search = request.args.get('search', '').strip()
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 20))
    offset = (page - 1) * limit

    query = """
        SELECT a.alert_id, a.device_id, a.alert_type, a.severity, a.title, a.description,
               a.status, a.resolved_at, a.timestamp, z.zone_name, u.name as resolved_by_name
        FROM alerts a
        LEFT JOIN zones z ON a.zone_id = z.zone_id
        LEFT JOIN users u ON a.resolved_by = u.user_id
        WHERE 1=1
    """
    args = []

    if severity != 'ALL':
        query += " AND a.severity = %s"
        args.append(severity)

    if status != 'ALL':
        query += " AND a.status = %s"
        args.append(status)

    if search:
        query += " AND (a.title LIKE %s OR a.description LIKE %s OR a.device_id LIKE %s)"
        args.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

    query += " ORDER BY a.timestamp DESC LIMIT %s OFFSET %s"
    args.extend([limit, offset])

    rows = query_db(query, tuple(args))

    # Total counts by severity
    count_rows = query_db("""
        SELECT severity, COUNT(*) as count 
        FROM alerts 
        WHERE status = 'ACTIVE' 
        GROUP BY severity
    """)
    severity_counts = {'CRITICAL': 0, 'WARNING': 0, 'INFO': 0}
    for r in count_rows:
        severity_counts[r['severity']] = r['count']

    return jsonify({
        'success': True,
        'alerts': rows,
        'counts': severity_counts,
        'page': page,
        'limit': limit
    })

@alerts_bp.route('/<int:alert_id>/resolve', methods=['PUT'])
@token_required
def resolve_alert(alert_id):
    """Marks an alert as resolved."""
    user_id = g.current_user['user_id']
    execute_db("""
        UPDATE alerts 
        SET status = 'RESOLVED', resolved_by = %s, resolved_at = NOW()
        WHERE alert_id = %s
    """, (user_id, alert_id))

    log_audit_event('ALERT_RESOLVED', 'ALERT', alert_id)
    return jsonify({'success': True, 'message': 'Alert marked as resolved.'})

@alerts_bp.route('/read-all', methods=['PUT'])
@token_required
def resolve_all_alerts():
    """Resolves all active alerts."""
    user_id = g.current_user['user_id']
    execute_db("""
        UPDATE alerts 
        SET status = 'RESOLVED', resolved_by = %s, resolved_at = NOW()
        WHERE status = 'ACTIVE'
    """, (user_id,))
    return jsonify({'success': True, 'message': 'All alerts resolved.'})

@alerts_bp.route('/<int:alert_id>', methods=['DELETE'])
@token_required
def delete_alert(alert_id):
    """Deletes or dismisses an alert record."""
    execute_db("DELETE FROM alerts WHERE alert_id = %s", (alert_id,))
    log_audit_event('ALERT_DELETED', 'ALERT', alert_id)
    return jsonify({'success': True, 'message': 'Alert deleted successfully.'})
