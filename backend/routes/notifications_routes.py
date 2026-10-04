from flask import Blueprint, request, jsonify, g
from backend.db import query_db, execute_db
from backend.auth_utils import token_required

notifications_bp = Blueprint('notifications_bp', __name__)

@notifications_bp.route('', methods=['GET'])
@token_required
def list_notifications():
    """Returns notifications for the current authenticated user with unread counter."""
    user_id = g.current_user['user_id']
    rows = query_db("""
        SELECT notification_id, title, message, category, severity, is_read, action_url, created_at
        FROM notifications
        WHERE user_id = %s
        ORDER BY created_at DESC
        LIMIT 20
    """, (user_id,))

    unread_row = query_db("""
        SELECT COUNT(*) as unread_count 
        FROM notifications 
        WHERE user_id = %s AND is_read = 0
    """, (user_id,), one=True)

    return jsonify({
        'success': True,
        'notifications': rows,
        'unread_count': unread_row['unread_count'] if unread_row else 0
    })

@notifications_bp.route('/<int:notif_id>/read', methods=['PUT'])
@token_required
def mark_read(notif_id):
    """Marks single notification as read."""
    user_id = g.current_user['user_id']
    execute_db("UPDATE notifications SET is_read = 1 WHERE notification_id = %s AND user_id = %s", (notif_id, user_id))
    return jsonify({'success': True, 'message': 'Notification marked as read.'})

@notifications_bp.route('/read-all', methods=['PUT'])
@token_required
def mark_all_read():
    """Marks all user notifications as read."""
    user_id = g.current_user['user_id']
    execute_db("UPDATE notifications SET is_read = 1 WHERE user_id = %s", (user_id,))
    return jsonify({'success': True, 'message': 'All notifications marked as read.'})
