from django.core.management.base import BaseCommand
from home.gesture_handler import HandGestureCollector

class Command(BaseCommand):
    help = 'Collect gesture samples for training'
    
    def add_arguments(self, parser):
        parser.add_argument(
            'gesture',
            type=str,
            help='Gesture name to collect (or "list" to see all available gestures)'
        )
        parser.add_argument(
            '--samples',
            type=int,
            default=30,
            help='Number of samples to collect (default: 30)'
        )
    
    def handle(self, *args, **options):
        gesture = options['gesture']
        num_samples = options['samples']
        
        collector = HandGestureCollector()
        
        if gesture.lower() == 'list':
            self.stdout.write(self.style.SUCCESS('Available gestures:'))
            for gesture_name, text_output in collector.gestures.items():
                self.stdout.write(f"  - {gesture_name}: {text_output}")
        else:
            if gesture not in collector.gestures:
                self.stdout.write(self.style.ERROR(f'Unknown gesture: {gesture}'))
                self.stdout.write('Available gestures:')
                for gesture_name, text_output in collector.gestures.items():
                    self.stdout.write(f"  - {gesture_name}: {text_output}")
            else:
                collector.collect_gesture_samples(gesture, num_samples)
                self.stdout.write(self.style.SUCCESS(f'Successfully collected samples for {gesture}'))
