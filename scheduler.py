import threading
import time
from datetime import datetime
from data_updater import update_all

class DataScheduler:
    def __init__(self, update_interval_hours=24):
        self.update_interval = update_interval_hours * 3600  # convert to seconds
        self.running = False
        self.thread = None
    
    def _run_updates(self):
        """Run the update task."""
        while self.running:
            try:
                print(f"\n🔄 [{datetime.now()}] Running scheduled data update...")
                update_all()
                print(f"✅ [{datetime.now()}] Update completed.")
            except Exception as e:
                print(f"❌ [{datetime.now()}] Update failed: {e}")
            
            # Wait for the next interval
            for _ in range(self.update_interval):
                if not self.running:
                    break
                time.sleep(1)
    
    def start(self):
        """Start the scheduler."""
        if self.running:
            print("⚠️ Scheduler is already running.")
            return
        
        print(f"⏰ Starting data scheduler (interval: {self.update_interval//3600} hours)")
        self.running = True
        self.thread = threading.Thread(target=self._run_updates, daemon=True)
        self.thread.start()
    
    def stop(self):
        """Stop the scheduler."""
        if not self.running:
            print("⚠️ Scheduler is not running.")
            return
        
        print("⏰ Stopping data scheduler...")
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("✅ Scheduler stopped.")

# Global scheduler instance
scheduler = DataScheduler(update_interval_hours=24)
