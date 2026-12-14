import re
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.db.models.deletion import ProtectedError
from catalog.models import Product
COLUMNS = ['id', 'category', 'series', 'name', 'variant', 'description', 'image', 'price', 'stock', 'status']
ESCAPES = {'n': '\n', 'r': '\r', 't': '\t', '0': '\0'}


def parse_inserts(sql, table):
    """mysqldump ki `INSERT INTO table VALUES (...),(...);` lines se rows (lists) nikalta hai."""
    rows = []
    for match in re.finditer(r'INSERT INTO `%s` VALUES ' % re.escape(table), sql):
        i, n = match.end(), len(sql)
        while i < n:
            while sql[i] in ' ,\r\n':
                i += 1
            if sql[i] == ';':
                break
            if sql[i] != '(':
                raise CommandError('SQL file samajh nahi aayi (position %d).' % i)
            i += 1
            row = []
            while True:
                if sql[i] == "'":                      # text value
                    i += 1
                    buf = []
                    while True:
                        c = sql[i]
                        if c == '\\':
                            buf.append(ESCAPES.get(sql[i + 1], sql[i + 1]))
                            i += 2
                        elif c == "'":
                            if sql[i + 1] == "'":
                                buf.append("'")
                                i += 2
                            else:
                                i += 1
                                break
                        else:
                            buf.append(c)
                            i += 1
                    row.append(''.join(buf))
                else:                                   # number ya NULL
                    j = i
                    while sql[j] not in ',)':
                        j += 1
                    token = sql[i:j]
                    i = j
                    if token == 'NULL':
                        row.append(None)
                    else:
                        row.append(int(token))
                if sql[i] == ',':
                    i += 1
                    continue
                i += 1                                   # ')'
                break
            rows.append(row)
    return rows


class Command(BaseCommand):
    help = 'PHP wale database backup (.sql) se products (images ke URL samet) Django database me daalta hai.'

    def add_arguments(self, parser):
        parser.add_argument('sql_file', nargs='?', default='istore_full_backup.sql',
                            help='Backup file ka path (default: istore_full_backup.sql, manage.py ke saath)')
        parser.add_argument('--update', action='store_true', help='Jo products pehle se hain unhe backup ke data se overwrite karo')
        parser.add_argument('--reset', action='store_true', help='Pehle saare maujooda products delete karo (sample/purana data hatane ke liye)')

    def handle(self, *args, **options):
        path = Path(options['sql_file'])
        if not path.exists():
            raise CommandError(f'File nahi mili: {path.resolve()}\nBackup file ko manage.py wale folder me rakhein ya poora path dein.')
        sql = path.read_text(encoding='utf-8-sig')
        rows = parse_inserts(sql, 'products')
        if not rows:
            raise CommandError('Is file me products table ka data nahi mila.')
        for r in rows:
            if len(r) != len(COLUMNS):
                raise CommandError(f'Product row me {len(r)} columns hain, {len(COLUMNS)} hone chahiye.')

        if options['reset']:
            try:
                deleted = Product.objects.all().delete()[0]
            except ProtectedError:
                raise CommandError('Reset nahi ho sakta: kuch products orders me use ho chuke hain.')
            self.stdout.write(f'{deleted} purane records delete hue.')

        created = updated = skipped = clashes = 0
        for r in rows:
            data = dict(zip(COLUMNS, r))
            pk = data.pop('id')
            data['variant'] = data['variant'] or None
            data['description'] = data['description'] or ''
            data['image'] = data['image'] or ''
            existing = Product.objects.filter(pk=pk).first()
            if existing is None:
                Product.objects.create(pk=pk, **data)
                created += 1
            elif options['update']:
                for k, v in data.items():
                    setattr(existing, k, v)
                existing.save()
                updated += 1
            else:
                skipped += 1
                if existing.name != data['name']:
                    clashes += 1

        self.stdout.write(self.style.SUCCESS(
            f'Backup me {len(rows)} products: {created} naye, {updated} update, {skipped} pehle se maujood (skip).'))
        if clashes:
            self.stdout.write(self.style.WARNING(
                f'{clashes} products ki ID par pehle se koi aur product para hai (shayad sample data). '
                'Sahi data ke liye chalayein: python manage.py seed_products --reset'))