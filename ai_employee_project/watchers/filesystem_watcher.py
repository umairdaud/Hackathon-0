# filesystem_watcher.py - Bronze Tier: Simple file movement
from watchdog.observers.polling import PollingObserver
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import shutil
import logging
import os
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
VAULT_PATH = os.getenv('VAULT_PATH')

if not VAULT_PATH:
    raise ValueError('VAULT_PATH must be set in .env file')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger('filesystem_watcher')

class InboxHandler(FileSystemEventHandler):
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'

        # Ensure directories exist
        self.inbox.mkdir(parents=True, exist_ok=True)
        self.needs_action.mkdir(parents=True, exist_ok=True)

        logger.info(f'Watching Inbox folder: {self.inbox}')
        logger.info(f'Needs Action folder: {self.needs_action}')

    def on_created(self, event):
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Skip hidden files (starting with .)
        if source.name.startswith('.'):
            return

        # Skip temp files (ending with .tmp or ~)
        if source.name.endswith('.tmp') or source.name.endswith('~'):
            return

        # Move to Needs_Action with timestamp if dest already exists
        dest = self.needs_action / source.name
        if dest.exists():
            timestamp = int(time.time())
            dest = self.needs_action / f'{timestamp}_{source.name}'
        try:
            shutil.move(str(source), str(dest))
            logger.info(f'Moved: {source.name} -> Needs_Action/')
            self.create_metadata(dest)
        except Exception as e:
            logger.error(f'Failed to move {source.name}: {e}')

    def create_metadata(self, dest: Path):
        """Create companion .md metadata file for moved file."""
        from datetime import datetime
        timestamp = int(time.time())
        name_without_ext = dest.stem
        meta_filename = f'FILE_{name_without_ext}.md'
        meta_path = self.needs_action / meta_filename

        # Prevent metadata overwrite
        if meta_path.exists():
            meta_filename = f'FILE_{name_without_ext}_{timestamp}.md'
            meta_path = self.needs_action / meta_filename

        try:
            file_text = dest.read_text(encoding='utf-8', errors='ignore')
        except Exception:
            file_text = '[Error reading file content]'

        content = (
            '---\n'
            'type: file_task\n'
            'source: filesystem\n'
            f'original_name: {dest.name}\n'
            f'original_path: Inbox/{dest.name}\n'
            f'created: {datetime.now().isoformat()}\n'
            'status: needs_action\n'
            '---\n\n'
            f'# Task Description\n'
            f'Process the file "{dest.name}" and generate a useful, clear, and structured response.\n\n'
            f'# File Content\n'
            f'{file_text}\n'
        )

        try:
            meta_path.write_text(content)
            logger.info(f'Created metadata: {meta_filename}')
        except Exception as e:
            logger.error(f'Failed to create metadata for {dest.name}: {e}')

def main():
    logger.info('Starting filesystem watcher (Bronze Tier)...')

    event_handler = InboxHandler(VAULT_PATH)
    observer = PollingObserver()
    observer.schedule(event_handler, str(event_handler.inbox), recursive=False)
    logger.info(f'Scheduled observer on path: {event_handler.inbox}')
    observer.start()
    logger.info('Observer started')

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        logger.info('Watcher stopped by user')
    observer.join()

if __name__ == '__main__':
    main()