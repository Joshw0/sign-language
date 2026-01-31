from django.core.management.base import BaseCommand
from home.model_trainer import GestureModelTrainer

class Command(BaseCommand):
    help = 'Train the gesture classification model'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--epochs',
            type=int,
            default=100,
            help='Number of training epochs (default: 100)'
        )
        parser.add_argument(
            '--test-size',
            type=float,
            default=0.2,
            help='Test set size ratio (default: 0.2)'
        )
    
    def handle(self, *args, **options):
        epochs = options['epochs']
        test_size = options['test_size']
        
        try:
            trainer = GestureModelTrainer()
            self.stdout.write(self.style.SUCCESS('Starting model training...'))
            history = trainer.train(epochs=epochs, test_size=test_size)
            self.stdout.write(self.style.SUCCESS('Model training completed successfully!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error during training: {str(e)}'))
