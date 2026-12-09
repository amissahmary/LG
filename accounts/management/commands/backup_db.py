import os
import subprocess
from datetime import datetime
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

class Command(BaseCommand):
    help = 'Dumps the MySQL database into the backups folder and removes old backups'

    def add_arguments(self, parser):
        parser.add_argument('--keep', type=int, default=14, help='How many backups to keep')

    def handle(self, *args, **options):
        db = settings.DATABASES['default']
        folder = settings.BASE_DIR / 'backups'
        folder.mkdir(exist_ok=True)
        target = folder / f'backup_{datetime.now():%Y%m%d_%H%M%S}.sql'

        exe = os.environ.get('MYSQLDUMP_PATH', 'mysqldump')
        cmd = [exe, f"--host={db['HOST'] or 'localhost'}", f"--port={db['PORT'] or 3306}",
               f"--user={db['USER']}", '--single-transaction', '--routines', db['NAME']]
        env = {**os.environ, 'MYSQL_PWD': db['PASSWORD']}   # keeps the password off the command line

        try:
            with open(target, 'wb') as out:
                result = subprocess.run(cmd, stdout=out, stderr=subprocess.PIPE, env=env)
        except FileNotFoundError:
            target.unlink(missing_ok=True)
            raise CommandError('mysqldump not found. Set MYSQLDUMP_PATH to its full path.')
        if result.returncode != 0:
            target.unlink(missing_ok=True)
            raise CommandError(result.stderr.decode(errors='replace'))

        old = sorted(folder.glob('backup_*.sql'))[:-options['keep']]
        for f in old:
            f.unlink()
        self.stdout.write(self.style.SUCCESS(f'Backup saved: {target.name} ({len(old)} old removed)'))