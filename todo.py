import pickle, datetime, re
import argparse
from datetime import date
from dateutil import parser as dateparser
from tabulate import tabulate
from datetime import timezone



"""
It is an object oriented task manager application that will allow you to enter tasks, 
save them to a file, and retrieve them all without moving your hands from the keyboard.
"""

"""
    Core task manager class supporting CLI operations. Data persists via pickled .todo.pickle file.
    
    Command functionalities:
    
    --add "task description" (--due DATE) (--priority {1,2,3})
        ► Creates new task with auto-incrementing unique ID
        ► Logic: Description required (quoted if multi-word), due date optional, 
          priority defaults to 1 (3=highest)
        ► Returns: "Created task <ID>"
    
    --list
        ► Lists all incomplete tasks
        ► Sorting logic: 
            1. Tasks with due dates: chronological ascending
            2. Tasks without due dates: appended after dated tasks
            3. Ties: higher priority first (3 > 2 > 1)
        ► Columns: ID, Age (days since creation), Due Date, Priority, Description
    
    --query TERM1 TERM2...
        ► Searches incomplete tasks for ANY matching terms (OR logic)
        ► Sorting: Same as --list
        ► Output format matches --list
    
    --done ID
        ► Marks specified task as completed
        ► Logic: Sets completion timestamp, excludes from --list/--query
        ► Returns: "Completed task <ID>"
    
    --delete ID
        ► Permanently removes task
        ► Returns: "Deleted task <ID>"
    
    --report
        ► Lists ALL tasks (completed + incomplete)
        ► Sorting: Same as --list
        ► Additional columns: Creation timestamp, Completion timestamp
        ► Used for debugging/historical tracking
"""




__author__ = "Zoey Chen"

FILENAME = '.todo.pickle'

# Task object
class Task:
    """Representation of a task
    
    Attributes:
                - created - date
                - completed - date
                - name - stri
                - unique id - number
                - priority - int value of 1, 2, or 3; 1 is default
                - due date - date, this is optional
    """
    # pass
    def __init__(self, name, unique_id, priority = 1, due = None):
        # pass
        # datetime
        self.created = datetime.datetime.now(timezone.utc)
        self.completed = None
        self.name = name
        self.unique_id = unique_id
        self.priority = priority
        self.due = due

# Tasks object

class Tasks:
    """A list of `Task` objects."""
   
    def __init__(self):
        """Read pickled tasks file into a list"""
        # List of Task objects
        self.tasks = [] 
        # your code here
        self.filename = FILENAME

        # self.words = self.pickle_tasks()
        # for i in self.words:
        #     self.tasks.append(i)
        try:
            # compile the pickle file to get records
            with open(self.filename, 'rb') as f:
                self.tasks = pickle.load(f)
                self.unique_id_list = [i.unique_id for i in self.tasks]
                # used for allocation of unique id
                self.max_task_id = max(self.unique_id_list)
                # print("AAA")
        # if it is the first time to use this, there is no pickle file
        except:
            print("Invalid file.")
            pass
        
    # save all to pickle
    def pickle_tasks(self):
        """Picle your task list to a file"""
        # your code here
        with open(self.filename, 'wb') as f:
            pickle.dump(self.tasks,f)

    # Complete the rest of the methods, change the method definitions as needed
    def list(self):
        # pass
        unsorted_tasks = []
        for i in self.tasks:
            if i.completed == None:
                unsorted_tasks.append(i)
                # print(i.name, i.priority, i.due)
        # according to sorting requirements
        sorted_tasks = sorted(unsorted_tasks, key=lambda x: (
        x.due if x.due is not None else datetime.datetime.max.date().strftime("%#m/%#d/%Y"), 
        x.priority  
    ), reverse=True)
        
        # print()
        # for i in sorted_tasks:
        #     print(i.name, i.priority, i.due)
        headers = ["ID", "Age", "Due Date", "Priority", "Task"]
        # print(type(sorted_tasks[0].created))
        # format
        print_table = tabulate([[i.unique_id, str((datetime.datetime.today().date() - i.created.date()).days)+'d', i.due if i.due != None else '-', i.priority, i.name] for i in sorted_tasks], headers=headers, tablefmt="plain")
        print(print_table)
        return print_table

    def report(self):
        # pass
        # dt = datetime.now(timezone.utc)
        # print(dt.strftime("%a %b %#d %H:%M:%S %Z %Y"))

        headers = ["ID", "Age", "Due Date", "Task", "Created", "Completed"]
        sorted_tasks = sorted(self.tasks, key=lambda x: (
        x.due if x.due is not None else datetime.datetime.max.date().strftime("%#m/%#d/%Y"), 
        x.priority  
    ), reverse=True)
        
        # need to change the format of datetime
        print_table = tabulate([[i.unique_id, str((datetime.datetime.today().date() - i.created.date()).days)+"d", 
                                 i.due if i.due != None else '-', i.name, i.created.strftime("%a %b %#d %H:%M:%S %Z %Y"), 
                                 i.completed.strftime("%a %b %#d %H:%M:%S %Z %Y") if i.completed != None else '-'] for i in sorted_tasks], 
                                 headers=headers, tablefmt="plain")
        print(print_table)







    def done(self, task_id):
        # pass
        task_complete_list = [i for i in self.tasks if i.unique_id == task_id]
        # find the required file, may not exist
        if len(task_complete_list) == 0:
            return None
        else:
            task_complete = task_complete_list[0]
            task_complete.completed = datetime.datetime.now(timezone.utc)
            # save all
            self.pickle_tasks()
            return task_id


    def delete(self, task_id):
        len_original = len(self.tasks)
        # find the required file, may not exist
        self.tasks = [i for i in self.tasks if i.unique_id != task_id]
        self.pickle_tasks()
        if len_original == len(self.tasks):
            return None
        return task_id




    def query(self, word_list):
        # pass
        # re pattern, satisfy any of []
        pattern = r"|".join(map(re.escape, word_list))
        tasks_list = self.tasks
        # get incomplete tasks
        incomplete_tasks_list = [i for i in tasks_list if i.completed is None]
        query_tasks_list = [i for i in incomplete_tasks_list if re.findall(pattern, i.name, flags=re.IGNORECASE)]
        headers = ["ID", "Age", "Due Date", "Priority", "Task"]
        sorted_tasks = sorted(query_tasks_list, key=lambda x: (
        x.due if x.due is not None else datetime.datetime.max.date().strftime("%#m/%#d/%Y"), 
        x.priority  
    ), reverse=True)
        print_table = tabulate([[i.unique_id, str((datetime.datetime.today().date() - i.created.date()).days)+"d", i.due if i.due != None else '-', i.priority, i.name] for i in sorted_tasks], headers=headers, tablefmt="plain")
        print(print_table)


    def add(self, name, priority, due):
        # pass
        # if first used, unique id =1, or =max+1
        try:
            unique_id = self.max_task_id+1
        except:
            unique_id = 1
        if due != None:
            due = due.strftime("%#m/%#d/%Y")
        new_task = Task(name, unique_id, priority, due)
        self.tasks.append(new_task)
        self.pickle_tasks()
        return new_task.unique_id


# change the format of datetime
def validate_date(date_str):
    try:
        return dateparser.parse(date_str)
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid date format: {date_str}")


# def convert_time(original_time):
#     return 


def main():
    parser = argparse.ArgumentParser(description='Todo List Manager')
    
    add_group = parser.add_argument_group('add options')
    add_group.add_argument('--add', type=str, metavar='"TASK"', 
                         help='Add new task with description')
    add_group.add_argument('--due', type=validate_date,
                           help='due date (MM/DD/YYYY)')
    add_group.add_argument('--priority', type=int, choices=range(1, 4),
                         help='Priority level (1-3)', metavar='1|2|3')
    add_group.add_argument('--list',action='store_true',
                         help='List incomplete tasks')
    add_group.add_argument('--query', type=str, required=False, 
                        nargs="+", help="return incomplete tasks")
    add_group.add_argument('--done', type=int, help="complete a task")
    add_group.add_argument('--delete', type=int, help="delete a task")
    add_group.add_argument('--report',action='store_true',
                         help='List all tasks')




    args = parser.parse_args()

    if args.report:
        Tasks().report()


    if args.delete:
        return_value = Tasks().delete(args.delete)
        if return_value != None:
            print(f"Deleted task {args.delete}")
        else:
            # no file
            print("Invalid task id")
            exit()




    if args.done:
        return_value = Tasks().done(args.done)
        # no file
        if return_value == None:
            print("Invalid task id.")
            exit()
        else:
            print(f"Completed task {args.done}")

    if args.query:
        # pass
        search_words_list = args.query
        Tasks().query(search_words_list)



    if args.add:
        # use int to be the name, invalid
        if args.add.isdigit():
            print("There was an error in creating your task. Run 'todo -h' for usage instructions.")
            exit()
        # try:
        description = args.add
        priority = args.priority or 1
        due_date = args.due or None
            
        task_id = Tasks().add(name=description, priority=priority, due=due_date)
        print(f"Created task: {task_id}")
        # except:
        #         print("There was an error in creating your task. Run 'todo -h' for usage instructions.")

        
    if args.list:
        Tasks().list()


if __name__ == '__main__':
    main()