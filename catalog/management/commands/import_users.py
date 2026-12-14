from datetime import datetime, timezone
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from catalog.management.commands.seed_products import parse_inserts

COLUMNS = ['id', 'name', 'email', 'password_hash', 'created_at', 'role']


class Command(BaseCommand):
    help = 'Purane PHP backup (.sql) ke users (passwords samet) Django me daalta hai.'

    def add_arguments(self, parser):
        parser.add_argument('sql_file', nargs='?', default='istore_full_backup.sql')
        parser.add_argument('--update', action='store_true',
                            help='Jo users pehle se hain unka naam, role aur password backup se overwrite karo')

    def handle(self, *args, **options):
        path = Path(options['sql_file'])
        if not path.exists():
            raise CommandError(f'File nahi mili: {path.resolve()}')
        rows = parse_inserts(path.read_text(encoding='utf-8-sig'), 'users')
        if not rows:
            raise CommandError('Is file me users table ka data nahi mila.')

        User = get_user_model()
        created = updated = skipped = 0
        for r in rows:
            if len(r) != len(COLUMNS):
                raise CommandError(f'User row me {len(r)} columns hain, {len(COLUMNS)} hone chahiye.')
            d = dict(zip(COLUMNS, r))
            email = d['email'].strip().lower()
            pw = d['password_hash']
            if pw.startswith('$2y$'):
                pw = '$2b$' + pw[4:]
            is_admin = d['role'] == 'admin'
            joined = datetime.strptime(d['created_at'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)

            user = User.objects.filter(email__iexact=email).first()
            if user is None:
                user = User(username=email[:150], email=email)
                created += 1
            elif options['update']:
                updated += 1
            else:
                skipped += 1
                continue

            user.first_name = (d['name'] or '')[:150]
            user.password = 'bcrypt$' + pw
            user.is_active = True
            user.is_staff = is_admin
            user.is_superuser = is_admin
            user.date_joined = joined
            user.save()

        self.stdout.write(self.style.SUCCESS(
            f'Backup me {len(rows)} users: {created} naye, {updated} update, {skipped} pehle se maujood (skip).'))