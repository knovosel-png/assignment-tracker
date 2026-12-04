
from dataclasses import dataclass
from drafter import *
from bakery import assert_equal


@dataclass
class Assignment:
    """Stores the information for one assignment."""
    name: str
    class_name: str
    due_date: str
    due_time: str  # Time the assignment is due, if the student knows it
    priority: str
    completed: bool  # True if the student has finished it


@dataclass
class State:
    """Keeps track of assignments and the selected filters."""
    assignments: list[Assignment]  # All assignments entered so far
    selected_class: str  # Which class to show, or "All"
    priority_filter: str  # Which priority to show, or "All"
    completed_count: int  # Number of finished assignments

def navigation() -> list:
    """Creates one horizontal row of buttons for the five main pages."""
    return [
        Button("Home", "index"),
        Button("Add Assignment", "add_assignment"),
        Button("View Assignments", "view_assignments"),
        Button("Progress Summary", "summary"),
        Button("Settings", "settings")
    ]


def count_completed(assignments: list[Assignment]) -> int:
    """Goes through the assignments and counts how many are completed."""
    # Start at zero and add one for each finished assignment.
    total = 0

    for assignment in assignments:
        if assignment.completed:
            total = total + 1

    return total


def matches_filters(state: State, assignment: Assignment) -> bool:
    """Checks if an assignment matches the class and priority filters."""
    # Both filters have to match before an assignment is shown.
    class_matches = False
    priority_matches = False

    if state.selected_class == "All":
        class_matches = True
    elif assignment.class_name == state.selected_class:
        class_matches = True

    if state.priority_filter == "All":
        priority_matches = True
    elif assignment.priority == state.priority_filter:
        priority_matches = True

    return class_matches and priority_matches


def get_classes(state: State) -> list[str]:
    """Makes a list of all the classes without repeating any."""
    # "All" lets the student see assignments from every class.
    classes = ["All"]

    for assignment in state.assignments:
        if assignment.class_name not in classes:
            classes.append(assignment.class_name)

    return classes


def get_percentage(state: State) -> float:
    """Calculates the percentage of assignments that are completed."""
    total = len(state.assignments)

    # Avoid dividing by zero when there are no assignments yet.
    if total == 0:
        return 0.0

    return round(state.completed_count / total * 100, 1)


@route
def index(state: State) -> Page:
    """Displays the home page with buttons to the other pages."""
    return Page(state, [
        Header("College Assignment Tracker"),
        "Welcome to your assignment tracker!",
        "Keep your classes, deadlines, and assignments organized.",
        Header("Main Menu", 2),
        *navigation()
    ])


@route
def add_assignment(state: State) -> Page:
    """Shows the form where users can enter a new assignment."""
    return Page(state, [
        Header("Add a New Assignment"),
        "Enter the details for your assignment below.",
        LineBreak(),
        "Assignment Name:",
        LineBreak(),
        TextBox(
            "name",
            placeholder="Example: Chapter 4 Homework",
            style_width="380px",
            style_padding="9px",
            style_border="1px solid #b8c4d6",
            style_border_radius="6px",
            style_background_color="#ffffff"
        ),
        LineBreak(),
        LineBreak(),
        "Class Name:",
        LineBreak(),
        TextBox(
            "class_name",
            placeholder="Example: Math 241",
            style_width="280px",
            style_padding="9px",
            style_border="1px solid #b8c4d6",
            style_border_radius="6px",
            style_background_color="#ffffff"
        ),
        LineBreak(),
        LineBreak(),
        "Due Date (MM-DD-YYYY):",
        LineBreak(),
        TextBox(
            "due_date",
            placeholder="MM-DD-YYYY",
            style_width="280px",
            style_padding="9px",
            style_border="1px solid #b8c4d6",
            style_border_radius="6px",
            style_background_color="#ffffff"
        ),
        LineBreak(),
        LineBreak(),
        "Due Time (optional):",
        LineBreak(),
        TextBox(
            "due_time",
            placeholder="Example: 11:59 PM",
            style_width="280px",
            style_padding="9px",
            style_border="1px solid #b8c4d6",
            style_border_radius="6px",
            style_background_color="#ffffff"
        ),
        LineBreak(),
        LineBreak(),
        "Priority:",
        LineBreak(),
        SelectBox(
            "priority",
            ["High", "Medium", "Low"],
            style_width="280px",
            style_padding="9px",
            style_border="1px solid #b8c4d6",
            style_border_radius="6px",
            style_background_color="#ffffff"
        ),
        LineBreak(),
        LineBreak(),
        Button(
            "Save Assignment",
            "save_assignment",
            style_background_color="#315b8a",
            style_color="#ffffff",
            style_padding="10px 18px",
            style_border_radius="7px"
        ),
        Header("Navigation", 3),
        *navigation()
    ])


@route
def save_assignment(state: State, name: str, class_name: str,
                    due_date: str, due_time: str, priority: str) -> Page:
    """Checks the form and adds the assignment, including its optional due time."""
    # strip() removes extra spaces so a blank name does not count.
    if name.strip() == "" or class_name.strip() == "":
        return Page(state, [
            Header("Missing Information"),
            "Please enter an assignment name and class.",
            Button("Try Again", "add_assignment")
        ])

    if due_date.strip() == "":
        return Page(state, [
            Header("Missing Due Date"),
            "Please enter a due date.",
            Button("Try Again", "add_assignment")
        ])

    # A new assignment starts as unfinished.
    new_assignment = Assignment(
        name.strip(),
        class_name.strip(),
        due_date.strip(),
        due_time.strip(),
        priority,
        False
    )

    # Add the new Assignment object to the list in State.
    state.assignments.append(new_assignment)

    return Page(state, [
        Header("Assignment Saved!"),
        "Your assignment has been added successfully.",
        *navigation()
    ])


@route
def view_assignments(state: State) -> Page:
    """Shows assignments that match the selected filters."""
    content = [
        Header("Your Assignments"),
        "Class Filter: " + state.selected_class,
        LineBreak(),
        "Priority Filter: " + state.priority_filter,
        LineBreak(),
        Button(
            "Change Filters",
            "settings",
            style_background_color="#315b8a",
            style_color="#ffffff",
            style_padding="8px 14px",
            style_border_radius="7px"
        ),
        LineBreak(),
        LineBreak()
    ]

    # Count how many assignments are visible after filtering.
    shown = 0

    # Use each position in the list for the complete/delete buttons.
    for index_number in range(len(state.assignments)):
        assignment = state.assignments[index_number]

        if matches_filters(state, assignment):
            shown = shown + 1

            # Each assignment is shown in its own card with space between details.
            assignment_card = [
                Header(assignment.name, 2),
                "Class: " + assignment.class_name,
                LineBreak(),
                "Due Date: " + assignment.due_date,
                LineBreak()
            ]

            # Only show a due time when the student entered one.
            if assignment.due_time.strip() != "":
                assignment_card.append("Due Time: " + assignment.due_time)
                assignment_card.append(LineBreak())

            assignment_card.append("Priority: " + assignment.priority)
            assignment_card.append(LineBreak())

            if assignment.completed:
                assignment_card.append("Status: Completed")
            else:
                assignment_card.append("Status: Not Completed")
                assignment_card.append(LineBreak())
                assignment_card.append(
                    Button(
                        "Mark Complete",
                        "complete_assignment",
                        [Argument("assignment_index", index_number)],
                        style_background_color="#315b8a",
                        style_color="#ffffff",
                        style_padding="8px 14px",
                        style_border_radius="7px"
                    )
                )

            assignment_card.append(LineBreak())
            assignment_card.append(
                Button(
                    "Delete Assignment",
                    "delete_assignment",
                    [Argument("assignment_index", index_number)],
                    style_background_color="#8b3a3a",
                    style_color="#ffffff",
                    style_padding="8px 14px",
                    style_border_radius="7px"
                )
            )

            content.append(
                Div(
                    *assignment_card,
                    style_background_color="#f5f7fb",
                    style_border="1px solid #d8e0eb",
                    style_border_radius="10px",
                    style_padding="14px",
                    style_margin="12px 0"
                )
            )

    if shown == 0:
        content.append("No assignments match your current filters.")
        content.append(LineBreak())
        content.append(LineBreak())

    # Put the navigation buttons at the bottom of the page.
    content.extend(navigation())

    return Page(state, content)


@route
def complete_assignment(state: State, assignment_index: int) -> Page:
    """Marks an assignment complete and updates the completed count."""
    if 0 <= assignment_index < len(state.assignments):
        assignment = state.assignments[assignment_index]

        # Only count it once, even if the button is used again.
        if not assignment.completed:
            assignment.completed = True
            state.completed_count = state.completed_count + 1

    return view_assignments(state)


@route
def delete_assignment(state: State, assignment_index: int) -> Page:
    """Removes an assignment and updates the completed count if needed."""
    if 0 <= assignment_index < len(state.assignments):
        assignment = state.assignments[assignment_index]

        # If it was finished, remove it from the completed total too.
        if assignment.completed:
            state.completed_count = state.completed_count - 1

        state.assignments.pop(assignment_index)

    return view_assignments(state)


@route
def summary(state: State) -> Page:
    """Shows how many assignments are completed and how many are left."""
    total = len(state.assignments)
    completed = state.completed_count
    # Unfinished assignments are everything not marked complete.
    unfinished = total - completed
    percentage = get_percentage(state)

    return Page(state, [
        Header("Progress Summary"),
        "Total Assignments: " + str(total),
        LineBreak(),
        LineBreak(),
        "Completed Assignments: " + str(completed),
        LineBreak(),
        LineBreak(),
        "Unfinished Assignments: " + str(unfinished),
        LineBreak(),
        LineBreak(),
        "Percentage Completed: " + str(percentage) + "%",
        LineBreak(),
        LineBreak(),
        *navigation()
    ])


@route
def settings(state: State) -> Page:
    """Shows the settings page where users can choose filters."""
    classes = get_classes(state)

    # A deleted class may no longer be an available option.
    if state.selected_class not in classes:
        state.selected_class = "All"

    return Page(state, [
        Header("Settings"),
        "Choose which assignments you want to see.",
        LineBreak(),
        "Filter by Class:",
        LineBreak(),
        SelectBox(
            "selected_class",
            classes,
            state.selected_class,
            style_width="280px",
            style_padding="9px",
            style_border="1px solid #b8c4d6",
            style_border_radius="6px",
            style_background_color="#ffffff"
        ),
        LineBreak(),
        LineBreak(),
        "Filter by Priority:",
        LineBreak(),
        SelectBox(
            "priority_filter",
            ["All", "High", "Medium", "Low"],
            state.priority_filter,
            style_width="280px",
            style_padding="9px",
            style_border="1px solid #b8c4d6",
            style_border_radius="6px",
            style_background_color="#ffffff"
        ),
        LineBreak(),
        LineBreak(),
        Button(
            "Apply Filters",
            "update_filters",
            style_background_color="#315b8a",
            style_color="#ffffff",
            style_padding="10px 18px",
            style_border_radius="7px"
        ),
        LineBreak(),
        Button(
            "Reset Filters",
            "reset_filters",
            style_background_color="#e6ebf2",
            style_color="#263445",
            style_padding="9px 16px",
            style_border_radius="7px"
        ),
        Header("Navigation", 3),
        *navigation()
    ])


@route
def update_filters(state: State, selected_class: str,
                   priority_filter: str) -> Page:
    """Updates the class and priority filters based on the user selections."""
    # Save these choices in State so other pages can use them.
    state.selected_class = selected_class
    state.priority_filter = priority_filter

    return view_assignments(state)


@route
def reset_filters(state: State) -> Page:
    """Clears both filters so the user can see all assignments again."""
    # Set both filters back to All instead of making the user change them
    # separately.
    state.selected_class = "All"
    state.priority_filter = "All"

    return view_assignments(state)


def make_test_state() -> State:
    """Creates example assignments to use when testing the website."""
    # One finished and one unfinished assignment for testing.
    return State([
        Assignment("Homework 1", "Math", "12-01-2026", "11:59 PM", "High", False),
        Assignment("Essay", "English", "12-05-2026", "", "Low", True)
    ], "All", "All", 1)


# Check the smaller functions before testing the website pages.
test_state = make_test_state()

assert_equal(count_completed(test_state.assignments), 1)
assert_equal(get_percentage(test_state), 50.0)
assert_equal(get_classes(test_state), ["All", "Math", "English"])
assert_equal(matches_filters(test_state, test_state.assignments[0]), True)


# Make sure each main page contains something we expect to see.
assert_has(index(make_test_state()), Header("College Assignment Tracker"))
assert_has(add_assignment(make_test_state()), TextBox("name"))
assert_has(add_assignment(make_test_state()), TextBox("due_time"))
assert_has(view_assignments(make_test_state()), Header("Your Assignments"))
assert_has(summary(make_test_state()), Header("Progress Summary"))
assert_has(settings(make_test_state()), Header("Settings"))


# Make sure saving adds a new assignment to the list.
test_state = State([], "All", "All", 0)

save_assignment(test_state, "Quiz", "Math", "12-10-2026", "11:59 PM", "High")

assert_equal(len(test_state.assignments), 1)
assert_equal(test_state.assignments[0].name, "Quiz")
assert_equal(test_state.completed_count, 0)


# An empty name should not create an assignment.
test_state = State([], "All", "All", 0)

save_assignment(test_state, "", "Math", "12-10-2026", "11:59 PM", "High")

assert_equal(len(test_state.assignments), 0)


# Completing an assignment should update both its status and the count.
test_state = make_test_state()

complete_assignment(test_state, 0)

assert_equal(test_state.assignments[0].completed, True)
assert_equal(test_state.completed_count, 2)


# Clicking complete twice should not count the same assignment twice.
complete_assignment(test_state, 0)

assert_equal(test_state.completed_count, 2)


# Deleting a finished assignment should lower the completed count.
test_state = make_test_state()

delete_assignment(test_state, 1)

assert_equal(len(test_state.assignments), 1)
assert_equal(test_state.completed_count, 0)


# Deleting unfinished work should leave the completed count alone.
test_state = make_test_state()

delete_assignment(test_state, 0)

assert_equal(len(test_state.assignments), 1)
assert_equal(test_state.completed_count, 1)


# Changing filters should update State and affect which assignments match.
test_state = make_test_state()

update_filters(test_state, "Math", "High")

assert_equal(test_state.selected_class, "Math")
assert_equal(test_state.priority_filter, "High")
assert_equal(matches_filters(test_state, test_state.assignments[0]), True)
assert_equal(matches_filters(test_state, test_state.assignments[1]), False)


# Resetting filters should let the user see assignments from every class and priority.
test_state = make_test_state()
test_state.selected_class = "Math"
test_state.priority_filter = "High"

reset_filters(test_state)

assert_equal(test_state.selected_class, "All")
assert_equal(test_state.priority_filter, "All")



set_website_title("College Assignment Tracker")

set_site_information(
    "Kira Novosel",
    "A website for organizing college assignments and tracking progress.",
    "Drafter documentation and AI assistance",
    "See the planning document in the GitHub repository.",
    []
)


start_server(State([], "All", "All", 0))


