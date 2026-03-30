from . import __version__ as app_version

app_name = "live_translation_manager"
app_title = "Live Translation Manager"
app_publisher = "Ahmed"
app_description = "Live Translation Manager for Frappe/ERPNext - Interactive in-browser translation system"
app_email = "ahmed@example.com"
app_license = "MIT"

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = "live_translation_manager.bundle.css"
app_include_js = "live_translation_manager.bundle.js"

# Boot session
boot_session = "live_translation_manager.boot.boot_session"
extend_bootinfo = "live_translation_manager.boot.extend_bootinfo"

# Session hooks
on_session_creation = "live_translation_manager.boot.on_session_creation"

# Website context
website_context = {
    "include_js": ["/assets/live_translation_manager/js/live_translation_manager.js"]
}

# Jinja environment
jenv = {
    "methods": [
        "live_translation_manager.utils.get_translation_manager_js"
    ]
}
# include js in doctype views
doctype_js = {
    "*": "public/js/live_translation_manager.js"
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
#	"methods": "live_translation_manager.utils.jinja_methods",
#	"filters": "live_translation_manager.utils.jinja_filters"
# }

# Fixtures
# --------

fixtures = [
	{
		"doctype": "Role",
		"filters": [
			[
				"name",
				"in",
				[
					"Translator"
				]
			]
		]
	}
]

# Installation
# ------------

# before_install = "live_translation_manager.install.before_install"
# after_install = "live_translation_manager.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "live_translation_manager.uninstall.before_uninstall"
# after_uninstall = "live_translation_manager.uninstall.after_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "live_translation_manager.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
#	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
#	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
#	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
#	"*": {
#		"on_update": "method",
#		"on_cancel": "method",
#		"on_trash": "method"
#	}
# }

# Scheduled Tasks
# ---------------

scheduler_events = {
	"daily": [
		"live_translation_manager.sync_utils.schedule_translation_sync"
	],
	"weekly": [
		"live_translation_manager.sync_utils.validate_translation_integrity"
	]
}

# Testing
# -------

# before_tests = "live_translation_manager.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
#	"frappe.desk.doctype.event.event.get_events": "live_translation_manager.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
#	"Task": "live_translation_manager.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["live_translation_manager.utils.before_request"]
# after_request = ["live_translation_manager.utils.after_request"]

# Job Events
# ----------
# before_job = ["live_translation_manager.utils.before_job"]
# after_job = ["live_translation_manager.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
#	{
#		"doctype": "{doctype_1}",
#		"filter_by": "{filter_by}",
#		"redact_fields": ["{field_1}", "{field_2}"],
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_2}",
#		"filter_by": "{filter_by}",
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_3}",
#		"strict": False,
#	},
#	{
#		"doctype": "{doctype_4}"
#	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
#	"live_translation_manager.auth.validate"
# ]

# Automatically update python controller files with type annotations for Frappe
# export_python_type_annotations = True