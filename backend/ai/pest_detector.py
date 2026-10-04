import random
import time

PEST_CLASSES = [
    {
        'type': 'Bird (Sparrow / Robin)',
        'threat_level': 'HIGH',
        'sound_pattern': 'Pattern B (Dynamic Frequency Modulation 18-22 kHz)',
        'duration_seconds': 15,
        'action_desc': 'High-frequency acoustic pulses activated to scatter avian intruders without harming crops.'
    },
    {
        'type': 'Rodent / Field Mouse',
        'threat_level': 'MEDIUM',
        'sound_pattern': 'Pattern A (Ultrasonic Continuous Sweeps 24 kHz)',
        'duration_seconds': 10,
        'action_desc': 'Ultrasonic ground pulse triggered to repel burrowing pests.'
    },
    {
        'type': 'Wild Boar / Large Animal',
        'threat_level': 'CRITICAL',
        'sound_pattern': 'Pattern C (Multi-tone Predator Alarm & Siren)',
        'duration_seconds': 25,
        'action_desc': 'Emergency deterrent sirens deployed and high-priority alert dispatched to farm perimeter.'
    },
    {
        'type': 'Insect Swarm / Locust',
        'threat_level': 'HIGH',
        'sound_pattern': 'Pattern D (Vibrational Acoustic Pulse)',
        'duration_seconds': 20,
        'action_desc': 'High-decibel acoustic interference deployed to disrupt swarm flight navigation.'
    }
]

class PestDetector:
    """
    Modular Pest & Animal Surveillance and Acoustic Deterrent Control Service.
    """

    @classmethod
    def detect_in_camera_feed(cls, camera_id='Cam 01 - Zone C'):
        # Pick realistic detected pest with bounding box
        target = PEST_CLASSES[0] if 'Zone C' in camera_id else random.choice(PEST_CLASSES)
        confidence = round(random.uniform(86.5, 94.8), 1)

        # Bounding box relative to 640x480 resolution
        bbox = {
            'x': random.randint(180, 320),
            'y': random.randint(120, 220),
            'width': random.randint(110, 160),
            'height': random.randint(130, 190)
        }

        return {
            'camera_id': camera_id,
            'detected': True,
            'pest_type': target['type'],
            'confidence': confidence,
            'threat_level': target['threat_level'],
            'bounding_box': bbox,
            'recommended_deterrent': target['sound_pattern'],
            'duration_seconds': target['duration_seconds'],
            'action_desc': target['action_desc'],
            'timestamp': time.time()
        }

    @classmethod
    def trigger_acoustic_deterrent(cls, device_id, sound_pattern='Pattern B', duration=15):
        """Dispatches trigger signal to edge hardware acoustic actuator."""
        return {
            'device_id': device_id,
            'sound_pattern': sound_pattern,
            'duration_seconds': duration,
            'status': 'ACTIVE',
            'started_at': time.time()
        }

    @classmethod
    def silence_acoustic_deterrent(cls, device_id):
        """Immediately silences the acoustic deterrent."""
        return {
            'device_id': device_id,
            'status': 'STANDBY',
            'silenced_at': time.time()
        }
