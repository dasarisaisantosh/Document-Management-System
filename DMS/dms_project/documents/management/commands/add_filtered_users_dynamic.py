from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
import ast

class Command(BaseCommand):
    help = 'Add users to groups based on dynamic Django ORM filters'

    def add_arguments(self, parser):
        parser.add_argument(
            'group_names',
            nargs='+',
            type=str,
            help='Name(s) of the group(s) to add users to'
        )
        parser.add_argument(
            '--filter',
            type=str,
            help="Django ORM filter as dictionary string. Example: \"{'is_staff': True, 'email__endswith': '@example.com'}\""
        )
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Remove all existing users from the groups before adding'
        )

    def handle(self, *args, **options):
        group_names = options['group_names']
        reset = options['reset']
        filter_str = options.get('filter')

        users = User.objects.all()

        # Apply dynamic filter if provided
        if filter_str:
            try:
                filter_dict = ast.literal_eval(filter_str)
                if not isinstance(filter_dict, dict):
                    raise ValueError("Filter must be a dictionary")
                users = users.filter(**filter_dict)
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Invalid filter: {e}"))
                return

        total_added = 0

        for group_name in group_names:
            group, _ = Group.objects.get_or_create(name=group_name)

            if reset:
                group.user_set.clear()
                self.stdout.write(self.style.SUCCESS(
                    f"Cleared all users from group '{group_name}'."
                ))

            users_to_add = users.exclude(groups=group)
            group.user_set.add(*users_to_add)
            count = users_to_add.count()
            total_added += count

            self.stdout.write(self.style.SUCCESS(
                f"Added {count} users to group '{group_name}'."
            ))

        self.stdout.write(self.style.SUCCESS(
            f"Finished! Total {total_added} users added to all groups."
        ))
        