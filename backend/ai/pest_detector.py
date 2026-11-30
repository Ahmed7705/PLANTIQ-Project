import random
import time

PEST_CLASSES = [
    {
        'type': 'Bird (Sparrow / Starling Flock)',
        'threat_level': 'HIGH',
        'sound_pattern': 'Pattern B (Falcon Predator Call + 22.5 kHz Ultrasonic)',
        'duration_seconds': 15,
        'action_desc': 'Species-specific falcon predator frequency and human-inaudible ultrasonic waves (22.5 kHz) emitted to repel birds cleanly.'
    },
    {
        'type': 'Rodent / Field Mouse',
        'threat_level': 'MEDIUM',
        'sound_pattern': 'Pattern A (24 kHz Ultrasonic Repellent - Inaudible to Humans)',
        'duration_seconds': 12,
        'action_desc': 'Targeted 24 kHz ultrasonic pulses (inaudible to humans) emitted to drive away burrowing rodents.'
    },
    {
        'type': 'Stray Animal / Perimeter Intruder',
        'threat_level': 'CRITICAL',
        'sound_pattern': 'Pattern C (25 kHz Canine/Animal Ultrasonic Deterrent)',
        'duration_seconds': 20,
        'action_desc': 'High-frequency ultrasonic repellent wave (inaudible to humans) activated to safely deter large animals from crops.'
    },
    {
        'type': 'Crow / Fruit-Eating Bird',
        'threat_level': 'HIGH',
        'sound_pattern': 'Pattern D (Hawk Distress & Ultrasonic Sweep 20-23 kHz)',
        'duration_seconds': 18,
        'action_desc': 'Targeted hawk predator acoustic signature deployed to protect fruiting crops without chemical repellents.'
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
