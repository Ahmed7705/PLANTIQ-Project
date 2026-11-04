import sys

def run_update():
    # Update app.js
    with open('frontend/js/app.js', 'r', encoding='utf-8') as f:
        text = f.read()

    replacements = [
        # Prescription cards
        ('style="border-top-color: #A8B59A;"', 'style="border-top-color: #10B981;"'),
        ('style="color: #A8B59A;">${p.irrigation_action', 'style="color: #0284C7;">${p.irrigation_action'),
        ('style="color: #A8B59A;">${p.nitrogen_action', 'style="color: #10B981;">${p.nitrogen_action'),
        ('style="border-top-color: #C8B6E2;"', 'style="border-top-color: #0284C7;"'),
        ('style="color: #C8B6E2;">${p.phosphorus_action', 'style="color: #0284C7;">${p.phosphorus_action'),
        ('style="border-top-color: #A68BC7;"', 'style="border-top-color: #6366F1;"'),
        ('style="color: #A68BC7;">${p.potassium_action', 'style="color: #6366F1;">${p.potassium_action'),

        # Soil moisture chart
        ('stroke="#A8B59A" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"', 'stroke="#10B981" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'),
        ('fill="#A8B59A" />`;', 'fill="#10B981" />`;'),

        # Donut chart
        ('stroke="#A8B59A" stroke-width="3.8" stroke-dasharray="${dist.healthy}', 'stroke="#10B981" stroke-width="3.8" stroke-dasharray="${dist.healthy}'),
        ('stroke="#A68BC7" stroke-width="3.8" stroke-dasharray="${dist.at_risk}', 'stroke="#F59E0B" stroke-width="3.8" stroke-dasharray="${dist.at_risk}'),
        ('stroke="#E05A67"', 'stroke="#EF4444"'),
        ('<span style="color: #A8B59A;">● ${I18N.t(\'healthy\')}', '<span style="color: #10B981;">● ${I18N.t(\'healthy\')}'),
        ('<span style="color: #A68BC7;">● ${I18N.t(\'at_risk\')}', '<span style="color: #F59E0B;">● ${I18N.t(\'at_risk\')}'),
        ('<span style="color: #E05A67;">● ${I18N.t(\'diseased\')}', '<span style="color: #EF4444;">● ${I18N.t(\'diseased\')}'),

        # Moisture gauge
        ('stroke="#A8B59A" stroke-dasharray="251.2" stroke-dashoffset="${251.2 - (251.2 * m.moisture)', 'stroke="#0284C7" stroke-dasharray="251.2" stroke-dashoffset="${251.2 - (251.2 * m.moisture)'),
        ('class="gauge-value-text" style="color: #A8B59A;">${m.moisture}%', 'class="gauge-value-text" style="color: #0284C7;">${m.moisture}%'),

        # Soil EC gauge
        ('stroke="#A68BC7" stroke-dasharray="251.2" stroke-dashoffset="${251.2 - (251.2 * Math.min(1.0, (m.ec || 1.85)', 'stroke="#F59E0B" stroke-dasharray="251.2" stroke-dashoffset="${251.2 - (251.2 * Math.min(1.0, (m.ec || 1.85)'),
        ('class="gauge-value-text" style="color: #A68BC7;', 'class="gauge-value-text" style="color: #F59E0B;'),

        # Progress bars
        ('width: ${(m.nitrogen / 120) * 100}%; background-color: #A8B59A;', 'width: ${(m.nitrogen / 120) * 100}%; background-color: #10B981;'),
        ('width: ${(m.phosphorus / 100) * 100}%; background-color: #C8B6E2;', 'width: ${(m.phosphorus / 100) * 100}%; background-color: #0284C7;'),
        ('width: ${(m.potassium / 120) * 100}%; background-color: #A68BC7;', 'width: ${(m.potassium / 120) * 100}%; background-color: #6366F1;'),

        # Health status & Battery
        ("h.health_status === 'HEALTHY' ? '#A8B59A' : (h.health_status === 'AT_RISK' ? '#E09F5A' : '#E05A67')", "h.health_status === 'HEALTHY' ? '#10B981' : (h.health_status === 'AT_RISK' ? '#F59E0B' : '#EF4444')"),
        ("d.battery_level < 20 ? '#E05A67' : '#A8B59A'", "d.battery_level < 20 ? '#EF4444' : '#10B981'"),
        ('font-weight: 800; color: #A8B59A;">${s.avg_moisture}%', 'font-weight: 800; color: #10B981;">${s.avg_moisture}%')
    ]

    count = 0
    for old, new in replacements:
        if old in text:
            text = text.replace(old, new)
            count += 1
        else:
            print(f'[Missed] {old[:40]}...')

    with open('frontend/js/app.js', 'w', encoding='utf-8') as f:
        f.write(text)

    print(f'Successfully applied {count} updates to app.js!')

if __name__ == '__main__':
    run_update()

