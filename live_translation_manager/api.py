import frappe
import frappe.translate
import csv
import os
import io
import glob
from frappe.utils import now, cstr
from frappe import _

def get_system_language():
	"""
	Get the current system language from Frappe settings
	"""
	try:
		# Get language from user preferences or system default
		language = frappe.local.lang or frappe.db.get_default("language") or "en"
		# Convert language codes like 'ar-SA' to 'ar'
		if '-' in language:
			language = language.split('-')[0]
		return language
	except:
		return "en"

def get_available_apps():
	"""
	Dynamically detect all available apps with translation files
	"""
	app_path = frappe.get_app_path("live_translation_manager")
	translations_dir = os.path.join(app_path, "translations")
	
	available_apps = []
	
	# Check for standard apps
	standard_apps = ["frappe", "erpnext", "hrms"]
	for app_name in standard_apps:
		app_dir = os.path.join(translations_dir, app_name)
		if os.path.exists(app_dir):
			available_apps.append(app_name)
	
	# Check for general folder
	general_dir = os.path.join(translations_dir, "general")
	if os.path.exists(general_dir):
		available_apps.append("general")
	
	# Dynamically detect other app folders
	if os.path.exists(translations_dir):
		for item in os.listdir(translations_dir):
			item_path = os.path.join(translations_dir, item)
			if os.path.isdir(item_path) and item not in available_apps and item not in standard_apps:
				available_apps.append(item)
	
	return available_apps

def get_all_translation_files(language_code=None):
	"""
	Get all translation files for a specific language across all apps
	Returns a dictionary with app names as keys and file paths as values
	If language_code is None, uses system language
	"""
	if language_code is None:
		language_code = get_system_language()
	
	app_path = frappe.get_app_path("live_translation_manager")
	translations_dir = os.path.join(app_path, "translations")
	
	translation_files = {}
	available_apps = get_available_apps()
	
	# Search for translation files in all available app directories
	for app_name in available_apps:
		if app_name == "general":
			# Handle general folder directly
			csv_file_path = os.path.join(translations_dir, "general", f"{language_code}.csv")
		else:
			# Handle standard app structure
			app_translation_dir = os.path.join(translations_dir, app_name, app_name, "translations")
			csv_file_path = os.path.join(app_translation_dir, f"{language_code}.csv")
		
		if os.path.exists(csv_file_path):
			translation_files[app_name] = csv_file_path
	
	# Also check for files directly in the translations directory (legacy)
	legacy_file_path = os.path.join(translations_dir, f"{language_code}.csv")
	if os.path.exists(legacy_file_path):
		translation_files["live_translation_manager"] = legacy_file_path
	
	return translation_files

def search_translation_in_files(source_text, language_code=None):
	"""
	Search for a translation across all translation files
	Returns the translation and the app where it was found
	If language_code is None, uses system language
	"""
	if language_code is None:
		language_code = get_system_language()
	
	translation_files = get_all_translation_files(language_code)
	
	for app_name, file_path in translation_files.items():
		try:
			with open(file_path, 'r', encoding='utf-8') as file:
				csv_reader = csv.reader(file)
				for row in csv_reader:
					if len(row) >= 2 and row[0] == source_text:
						return {
							"translation": row[1],
							"exists": True,
							"app": app_name,
							"file_path": file_path
						}
		except Exception as e:
			frappe.log_error(f"Error reading translation file {file_path}: {str(e)}", "Translation Search Error")
			continue
	
	return {"translation": "", "exists": False, "app": None, "file_path": None}

def determine_translation_app(source_text, language_code=None):
	"""
	Determine which app a translation should belong to based on context
	Priority: ERPNext > HRMS > Frappe > General > live_translation_manager
	If language_code is None, uses system language
	"""
	if language_code is None:
		language_code = get_system_language()
	
	# First check if the translation already exists somewhere
	existing = search_translation_in_files(source_text, language_code)
	if existing["exists"]:
		return existing["app"]
	
	# If not found, determine based on common patterns
	source_lower = source_text.lower()
	
	# ERPNext specific terms
	erpnext_keywords = [
		"customer", "supplier", "item", "sales", "purchase", "invoice", "quotation",
		"delivery", "receipt", "payment", "account", "journal", "ledger", "stock",
		"warehouse", "manufacturing", "bom", "work order", "project", "task",
		"timesheet", "expense", "asset", "loan", "tax", "gst", "company"
	]
	
	# HRMS specific terms
	hrms_keywords = [
		"employee", "salary", "payroll", "leave", "attendance", "shift", "holiday",
		"appraisal", "training", "recruitment", "job", "applicant", "interview",
		"department", "designation", "branch", "hr"
	]
	
	# Frappe specific terms (core framework)
	frappe_keywords = [
		"user", "role", "permission", "doctype", "field", "form", "list", "report",
		"dashboard", "workspace", "module", "app", "system", "settings", "email",
		"notification", "workflow", "custom", "print", "format", "translation"
	]
	
	# Check for keyword matches
	for keyword in erpnext_keywords:
		if keyword in source_lower:
			return "erpnext"
	
	for keyword in hrms_keywords:
		if keyword in source_lower:
			return "hrms"
	
	for keyword in frappe_keywords:
		if keyword in source_lower:
			return "frappe"
	
	# Default to ERPNext for business terms, Frappe for system terms
	if any(word in source_lower for word in ["business", "financial", "accounting", "commercial"]):
		return "erpnext"
	
	# Check if general folder exists for custom translations
	available_apps = get_available_apps()
	if "general" in available_apps:
		# For unknown/custom terms, use general folder
		if not any(word in source_lower for word in ["system", "technical", "framework", "core"]):
			return "general"
	
	# Default to frappe for system/technical terms
	return "frappe"

def get_or_create_translation_file(app_name, language_code="ar"):
	"""
	Get the path to a translation file, creating the directory structure if needed
	"""
	app_path = frappe.get_app_path("live_translation_manager")
	translations_dir = os.path.join(app_path, "translations")
	
	if app_name == "live_translation_manager":
		csv_file_path = os.path.join(translations_dir, f"{language_code}.csv")
	elif app_name == "general":
		# Handle general folder for custom/future app translations
		general_dir = os.path.join(translations_dir, "general")
		if not os.path.exists(general_dir):
			os.makedirs(general_dir)
		csv_file_path = os.path.join(general_dir, f"{language_code}.csv")
	else:
		app_translation_dir = os.path.join(translations_dir, app_name, app_name, "translations")
		if not os.path.exists(app_translation_dir):
			os.makedirs(app_translation_dir)
		csv_file_path = os.path.join(app_translation_dir, f"{language_code}.csv")
	
	return csv_file_path

@frappe.whitelist()
def save_translation(source_text, translated_text, language_code=None, target_app=None):
	"""
	Save a single translation across ALL files that contain the same source text
	This eliminates duplicate translation issues by updating all relevant files
	If language_code is None, uses system language
	"""
	try:
		# Use system language if not provided
		if language_code is None:
			language_code = get_system_language()
		
		# Validate inputs
		if not source_text or not translated_text:
			frappe.throw(_("Source text and translated text are required"))
		
		# Check permissions
		if not frappe.has_permission("Translation File", "write"):
			frappe.throw(_("You don't have permission to save translations"))
		
		# Use the new bulk update function to update across all files
		bulk_result = update_translation_across_all_files(source_text, translated_text, language_code)
		
		# If no files were updated, create a new translation in the appropriate app
		if bulk_result.get("total_updates", 0) == 0:
			# Determine which app this translation belongs to
			if not target_app:
				target_app = determine_translation_app(source_text, language_code)
			
			# Get the appropriate CSV file path
			csv_file_path = get_or_create_translation_file(target_app, language_code)
			
			# Read existing translations
			existing_translations = {}
			if os.path.exists(csv_file_path):
				with open(csv_file_path, 'r', encoding='utf-8') as file:
					csv_reader = csv.reader(file)
					for row in csv_reader:
						if len(row) >= 2:
							existing_translations[row[0]] = row[1]
			
			# Add the new translation
			existing_translations[source_text] = translated_text
			
			# Write back to CSV file
			with open(csv_file_path, 'w', encoding='utf-8', newline='') as file:
				csv_writer = csv.writer(file)
				for source, translation in existing_translations.items():
					csv_writer.writerow([source, translation])
			
			# Clear translation cache
			clear_translation_cache(language_code)
			
			# Log the new translation
			frappe.log_error(
				f"New translation created in {target_app}: '{source_text}' -> '{translated_text}' by {frappe.session.user}",
				"Translation Creation"
			)
			
			return {
				"status": "success",
				"message": _("New translation created successfully"),
				"source_text": source_text,
				"translated_text": translated_text,
				"app": target_app,
				"file_path": csv_file_path,
				"total_updates": 1,
				"updated_files": [{"app": target_app, "file_path": csv_file_path}]
			}
		else:
			# Return the bulk update result with enhanced message
			updated_files_count = bulk_result.get("total_updates", 0)
			return {
				"status": "success",
				"message": _("Translation updated across {0} files successfully").format(updated_files_count),
				"source_text": source_text,
				"translated_text": translated_text,
				"total_updates": updated_files_count,
				"updated_files": bulk_result.get("updated_files", [])
			}
		
	except Exception as e:
		frappe.log_error(f"Error saving translation: {str(e)}", "Translation Save Error")
		frappe.throw(_("Error saving translation: {0}").format(str(e)))

@frappe.whitelist()
def clear_translation_cache(language_code="ar"):
	"""
	Clear translation cache for the specified language using Frappe's internal cache keys
	"""
	try:
		# Use Frappe's built-in clear_cache function which clears all translation caches
		frappe.translate.clear_cache()
		
		# Also clear bootinfo cache which contains the __messages for frontend
		frappe.cache().delete_key('bootinfo')
		
		# Clear language-specific caches
		frappe.cache().delete_key(f'lang_{language_code}')
		frappe.cache().delete_key(f'lang_user_translations:{language_code}')
		frappe.cache().delete_key(f'merged_translations:{language_code}')
		
		# Clear global caches
		frappe.cache().delete_key('languages')
		frappe.cache().delete_key('languages_with_name')
		
		return {"status": "success", "message": "Translation cache cleared successfully"}
		
	except Exception as e:
		frappe.log_error(f"Error clearing translation cache: {str(e)}", "Cache Clear Error")
		return {"status": "error", "message": str(e)}

@frappe.whitelist()
def get_translation(source_text, language_code="ar"):
	"""
	Get the current translation for a source text from any app
	"""
	try:
		# Clear translation cache using the improved function
		clear_translation_cache(language_code)
		
		result = search_translation_in_files(source_text, language_code)
		return result
		
	except Exception as e:
		frappe.log_error(f"Error getting translation: {str(e)}", "Translation Get Error")
		return {"translation": "", "exists": False, "app": None, "file_path": None}

@frappe.whitelist()
def reverse_translation_lookup(translated_text, language_code=None):
	"""
	Find the English source text from a translated text (reverse lookup)
	This is useful when the system language is not English and user clicks on translated text
	"""
	try:
		if not language_code:
			language_code = get_system_language()
		
		# If the language is English, return the text as is (it's already the source)
		if language_code == 'en':
			return {
				"source_text": translated_text,
				"translation": translated_text,
				"exists": True,
				"app": None,
				"file_path": None
			}
		
		translation_files = get_all_translation_files(language_code)
		
		for app_name, file_path in translation_files.items():
			if not os.path.exists(file_path):
				continue
				
			try:
				with open(file_path, 'r', encoding='utf-8') as csvfile:
					reader = csv.reader(csvfile)
					for row in reader:
						if len(row) >= 2:
							msgid = row[0].strip().strip('"')  # English source
							msgstr = row[1].strip().strip('"')  # Translated text
							
							# Check if the translated text matches what we're looking for
							if msgstr == translated_text:
								return {
									"source_text": msgid,
									"translation": msgstr,
									"exists": True,
									"app": app_name,
									"file_path": file_path
								}
			except Exception as e:
				frappe.log_error(f"Error reading translation file {file_path}: {str(e)}", "Reverse Translation Lookup Error")
				continue
		
		# If not found, return the original text as source (might be untranslated English)
		return {
			"source_text": translated_text,
			"translation": "",
			"exists": False,
			"app": None,
			"file_path": None
		}
		
	except Exception as e:
		frappe.log_error(f"Error in reverse translation lookup: {str(e)}", "Reverse Translation Lookup Error")
		return {
			"source_text": translated_text,
			"translation": "",
			"exists": False,
			"app": None,
			"file_path": None
		}

@frappe.whitelist()
def get_all_translations(language_code="ar", app_filter=None):
	"""
	Get all translations from all apps or a specific app
	"""
	try:
		if not frappe.has_permission("Translation File", "read"):
			frappe.throw(_("You don't have permission to read translations"))
		
		translation_files = get_all_translation_files(language_code)
		all_translations = []
		
		for app_name, file_path in translation_files.items():
			if app_filter and app_name != app_filter:
				continue
				
			try:
				with open(file_path, 'r', encoding='utf-8') as file:
					csv_reader = csv.reader(file)
					for row in csv_reader:
						if len(row) >= 2:
							all_translations.append({
								"source": row[0],
								"translation": row[1],
								"app": app_name,
								"file_path": file_path
							})
			except Exception as e:
				frappe.log_error(f"Error reading translation file {file_path}: {str(e)}", "Translation Read Error")
				continue
		
		return {
			"translations": all_translations,
			"total_count": len(all_translations),
			"apps": list(translation_files.keys())
		}
		
	except Exception as e:
		frappe.log_error(f"Error getting all translations: {str(e)}", "Translation Get All Error")
		frappe.throw(_("Error getting all translations: {0}").format(str(e)))

@frappe.whitelist()
def bulk_save_translations(translations_data, language_code="ar"):
	"""
	Save multiple translations at once, automatically determining the correct app for each
	translations_data should be a list of {"source": "text", "translation": "text", "app": "optional"} objects
	"""
	try:
		if not frappe.has_permission("Translation File", "write"):
			frappe.throw(_("You don't have permission to save translations"))
		
		if not translations_data:
			frappe.throw(_("No translation data provided"))
		
		# Parse translations_data if it's a string
		if isinstance(translations_data, str):
			import json
			translations_data = json.loads(translations_data)
		
		# Group translations by app
		app_translations = {}
		
		for item in translations_data:
			if "source" in item and "translation" in item:
				target_app = item.get("app") or determine_translation_app(item["source"], language_code)
				
				if target_app not in app_translations:
					app_translations[target_app] = {}
				
				app_translations[target_app][item["source"]] = item["translation"]
		
		# Save translations for each app
		updated_count = 0
		for app_name, translations in app_translations.items():
			csv_file_path = get_or_create_translation_file(app_name, language_code)
			
			# Read existing translations
			existing_translations = {}
			if os.path.exists(csv_file_path):
				with open(csv_file_path, 'r', encoding='utf-8') as file:
					csv_reader = csv.reader(file)
					for row in csv_reader:
						if len(row) >= 2:
							existing_translations[row[0]] = row[1]
			
			# Update translations
			existing_translations.update(translations)
			updated_count += len(translations)
			
			# Write back to CSV file
			with open(csv_file_path, 'w', encoding='utf-8', newline='') as file:
				csv_writer = csv.writer(file)
				for source, translation in existing_translations.items():
					csv_writer.writerow([source, translation])
		
		# Clear translation cache
		frappe.cache().delete_key(f'lang_{language_code}')
		frappe.cache().delete_key('bootinfo')
		
		return {
			"status": "success",
			"message": _("Bulk translations saved successfully"),
			"updated_count": updated_count,
			"apps_updated": list(app_translations.keys())
		}
		
	except Exception as e:
		frappe.log_error(f"Error saving bulk translations: {str(e)}", "Bulk Translation Save Error")
		frappe.throw(_("Error saving bulk translations: {0}").format(str(e)))

@frappe.whitelist()
def sync_translations_to_apps(language_code="ar"):
	"""
	Sync translations back to the original app directories for portability
	"""
	try:
		if not frappe.has_permission("Translation File", "write"):
			frappe.throw(_("You don't have permission to sync translations"))
		
		translation_files = get_all_translation_files(language_code)
		synced_apps = []
		
		# First, handle general translations by merging them into Frappe
		general_translations = {}
		if "general" in translation_files and os.path.exists(translation_files["general"]):
			try:
				with open(translation_files["general"], 'r', encoding='utf-8') as f:
					reader = csv.reader(f)
					next(reader)  # Skip header
					for row in reader:
						if len(row) >= 2:
							general_translations[row[0]] = row[1]
			except Exception as e:
				frappe.log_error(f"Error reading general translations: {str(e)}", "General Translation Error")

		for app_name, source_file_path in translation_files.items():
			if app_name == "live_translation_manager":
				continue  # Skip the legacy file
			
			# Skip the general folder as it will be merged into Frappe
			if app_name == "general":
				continue
			
			try:
				# Get the target path in the original app
				target_app_path = frappe.get_app_path(app_name)
				target_file_path = os.path.join(target_app_path, "translations", f"{language_code}.csv")
				
				# Create target directory if it doesn't exist
				target_dir = os.path.dirname(target_file_path)
				if not os.path.exists(target_dir):
					os.makedirs(target_dir)
				
				# For Frappe app, merge general translations
				if app_name == "frappe" and general_translations:
					# Read existing translations from source
					existing_translations = {}
					if os.path.exists(source_file_path):
						with open(source_file_path, 'r', encoding='utf-8') as f:
							reader = csv.reader(f)
							next(reader)  # Skip header
							for row in reader:
								if len(row) >= 2:
									existing_translations[row[0]] = row[1]
					
					# Merge general translations (general translations take precedence)
					merged_translations = {**existing_translations, **general_translations}
					
					# Write merged translations to target
					with open(target_file_path, 'w', encoding='utf-8', newline='') as f:
						writer = csv.writer(f)
						writer.writerow(['msgid', 'msgstr'])
						for source, translation in merged_translations.items():
							writer.writerow([source, translation])
				else:
					# Copy the file normally for other apps
					import shutil
					shutil.copy2(source_file_path, target_file_path)
				
				synced_apps.append(app_name)
			except Exception as app_error:
				frappe.log_error(f"Error syncing to app {app_name}: {str(app_error)}", "App Sync Error")
				# Continue with other apps even if one fails
				continue
		
		# Clear translation cache to reload updated translations
		clear_translation_cache(language_code)
		
		return {
			"status": "success",
			"message": _("Translations synced successfully"),
			"synced_apps": synced_apps
		}
		
	except Exception as e:
		frappe.log_error(f"Error syncing translations: {str(e)}", "Translation Sync Error")
		frappe.throw(_("Error syncing translations: {0}").format(str(e)))

@frappe.whitelist()
def check_user_translation_permission():
	"""
	Check if the current user has permission to use translation features
	"""
	try:
		# Check if user has System Manager role or Translator role
		user_roles = frappe.get_roles(frappe.session.user)
		
		has_permission = (
			"System Manager" in user_roles or 
			"Translator" in user_roles or
			frappe.has_permission("Translation File", "write")
		)
		
		return {
			"has_permission": has_permission,
			"user_roles": user_roles,
			"user": frappe.session.user
		}
		
	except Exception as e:
		frappe.log_error(f"Error checking translation permission: {str(e)}", "Permission Check Error")
		return {"has_permission": False, "user_roles": [], "user": frappe.session.user}

@frappe.whitelist()
def get_translation_stats(language_code="ar"):
	"""
	Get statistics about translations across all apps
	"""
	try:
		if not frappe.has_permission("Translation File", "read"):
			frappe.throw(_("You don't have permission to read translations"))
		
		translation_files = get_all_translation_files(language_code)
		stats = {}
		total_translations = 0
		
		for app_name, file_path in translation_files.items():
			try:
				with open(file_path, 'r', encoding='utf-8') as file:
					csv_reader = csv.reader(file)
					count = sum(1 for row in csv_reader if len(row) >= 2)
					stats[app_name] = count
					total_translations += count
			except Exception as e:
				stats[app_name] = 0
				frappe.log_error(f"Error reading translation file {file_path}: {str(e)}", "Translation Stats Error")
		
		return {
			"stats": stats,
			"total_translations": total_translations,
			"available_apps": list(translation_files.keys())
		}
		
	except Exception as e:
		frappe.log_error(f"Error getting translation stats: {str(e)}", "Translation Stats Error")
		frappe.throw(_("Error getting translation stats: {0}").format(str(e)))

@frappe.whitelist()
def export_translations(language_code="ar", app_name=None):
	"""
	Export translations as a downloadable CSV file
	If app_name is provided, export only that app's translations
	Otherwise, export all translations
	"""
	try:
		if not frappe.has_permission("Translation File", "read"):
			frappe.throw(_("You don't have permission to export translations"))
		
		if app_name:
			# Export specific app
			translation_files = get_all_translation_files(language_code)
			if app_name not in translation_files:
				frappe.throw(_("No translation file found for app: {0}").format(app_name))
			
			file_path = translation_files[app_name]
			with open(file_path, 'r', encoding='utf-8') as file:
				content = file.read()
			
			filename = f"translations_{app_name}_{language_code}_{now().replace(' ', '_').replace(':', '-')}.csv"
		else:
			# Export all translations
			all_translations_result = get_all_translations(language_code)
			
			# Create CSV content
			output = io.StringIO()
			csv_writer = csv.writer(output)
			csv_writer.writerow(["Source", "Translation", "App"])  # Header
			
			for translation in all_translations_result["translations"]:
				csv_writer.writerow([
					translation["source"],
					translation["translation"],
					translation["app"]
				])
			
			content = output.getvalue()
			filename = f"all_translations_{language_code}_{now().replace(' ', '_').replace(':', '-')}.csv"
		
		# Create a file response
		frappe.local.response.filename = filename
		frappe.local.response.filecontent = content
		frappe.local.response.type = "download"
		
	except Exception as e:
		frappe.log_error(f"Error exporting translations: {str(e)}", "Translation Export Error")
		frappe.throw(_("Error exporting translations: {0}").format(str(e)))

@frappe.whitelist()
def get_sync_status():
	"""
	Get the current sync status between live_translation_manager and original apps
	"""
	try:
		permission_check = check_user_translation_permission()
		if not permission_check["has_permission"]:
			frappe.throw(_("You don't have permission to check sync status"))
		
		from live_translation_manager.sync_utils import get_sync_status as get_status
		return get_status()
		
	except Exception as e:
		frappe.log_error(f"Error getting sync status: {str(e)}", "Sync Status")
		return {'status': 'error', 'message': str(e)}

@frappe.whitelist()
def backup_original_translations(language_code="ar"):
	"""
	Create backup of original translation files
	"""
	try:
		permission_check = check_user_translation_permission()
		if not permission_check["has_permission"]:
			frappe.throw(_("You don't have permission to backup translations"))
		
		from live_translation_manager.sync_utils import backup_original_translations as backup
		return backup(language_code)
		
	except Exception as e:
		frappe.log_error(f"Error creating backup: {str(e)}", "Translation Backup")
		return {'status': 'error', 'message': str(e)}

@frappe.whitelist()
def validate_translation_integrity():
	"""
	Validate translation file integrity
	"""
	try:
		permission_check = check_user_translation_permission()
		if not permission_check["has_permission"]:
			frappe.throw(_("You don't have permission to validate translations"))
		
		from live_translation_manager.sync_utils import validate_translation_integrity as validate
		return validate()
		
	except Exception as e:
		frappe.log_error(f"Error validating translations: {str(e)}", "Translation Validation")
		return {'status': 'error', 'message': str(e)}

@frappe.whitelist()
def get_translation_statistics(language_code="ar"):
	"""
	Get comprehensive translation statistics
	"""
	try:
		permission_check = check_user_translation_permission()
		if not permission_check["has_permission"]:
			frappe.throw(_("You don't have permission to view translation statistics"))
		
		all_files = get_all_translation_files(language_code)
		stats = {}
		total_translations = 0
		
		for app_name, file_path in all_files.items():
			if os.path.exists(file_path):
				with open(file_path, 'r', encoding='utf-8') as file:
					lines = file.readlines()
					# Skip header line
					translation_count = len(lines) - 1 if lines else 0
					stats[app_name] = {
						'file_exists': True,
						'translation_count': translation_count,
						'file_size': os.path.getsize(file_path),
						'last_modified': os.path.getmtime(file_path)
					}
					total_translations += translation_count
			else:
				stats[app_name] = {
					'file_exists': False,
					'translation_count': 0,
					'file_size': 0,
					'last_modified': None
				}
		
		return {
			'status': 'success',
			'language_code': language_code,
			'apps': stats,
			'total_translations': total_translations,
			'total_apps': len(stats)
		}
		
	except Exception as e:
		frappe.log_error(f"Error getting translation statistics: {str(e)}", "Translation Statistics")
		return {'status': 'error', 'message': str(e)}

@frappe.whitelist()
def apply_pending_translations(language_code=None):
	"""
	Apply all pending translations by syncing them to their respective apps
	This is called when translation mode is turned off to ensure changes persist
	"""
	try:
		# Check permissions
		permission_check = check_user_translation_permission()
		if not permission_check["has_permission"]:
			frappe.throw(_("You don't have permission to apply translations"))
		
		# Use system language if not provided
		if language_code is None:
			language_code = get_system_language()
		
		# Get all translation files that have been modified
		translation_files = get_all_translation_files(language_code)
		applied_apps = []
		
		# Sync translations to their respective apps
		sync_result = sync_translations_to_apps(language_code)
		
		if sync_result.get("status") == "success":
			applied_apps = sync_result.get("synced_apps", [])
			
			# Clear translation cache to reload updated translations
			frappe.translate.clear_cache()
			
			# Also clear general cache
			frappe.clear_cache()
			
			return {
				"status": "success",
				"message": _("Pending translations applied successfully"),
				"applied_apps": applied_apps,
				"language_code": language_code
			}
		else:
			return {
				"status": "error",
				"message": _("Error applying translations: {0}").format(sync_result.get("message", "Unknown error"))
			}
		
	except Exception as e:
		frappe.log_error(f"Error applying pending translations: {str(e)}", "Apply Translations Error")
		return {
			"status": "error",
			"message": _("Error applying translations: {0}").format(str(e))
		}

@frappe.whitelist()
def update_translation_across_all_files(source_text, translated_text, language_code="ar"):
	"""
	Update a translation across all files that contain the same source text.
	This ensures consistency and eliminates duplicate translation issues.
	"""
	try:
		if not source_text or not translated_text:
			return {
				"status": "error",
				"message": _("Source text and translated text are required")
			}

		# Get all translation files for the language
		all_files = get_all_translation_files(language_code)
		updated_files = []
		total_updates = 0

		for file_info in all_files:
			file_path = file_info["file_path"]
			app_name = file_info["app"]
			
			try:
				# Read current translations
				translations = {}
				file_updated = False
				
				if os.path.exists(file_path):
					with open(file_path, 'r', encoding='utf-8') as f:
						reader = csv.reader(f)
						next(reader, None)  # Skip header
						for row in reader:
							if len(row) >= 2:
								translations[row[0]] = row[1]
				
				# Check if this file contains the source text
				if source_text in translations:
					# Update the translation
					old_translation = translations[source_text]
					translations[source_text] = translated_text
					file_updated = True
					
					# Write back to file
					with open(file_path, 'w', encoding='utf-8', newline='') as f:
						writer = csv.writer(f)
						writer.writerow(["Source Text", "Translated Text"])
						for src, trans in translations.items():
							writer.writerow([src, trans])
					
					updated_files.append({
						"app": app_name,
						"file_path": file_path,
						"old_translation": old_translation,
						"new_translation": translated_text
					})
					total_updates += 1
					
					frappe.log_error(
						f"Updated translation in {app_name}: '{source_text}' from '{old_translation}' to '{translated_text}'",
						"Translation Update"
					)
			
			except Exception as file_error:
				frappe.log_error(
					f"Error updating file {file_path}: {str(file_error)}",
					"Translation File Update Error"
				)
				continue

		# Clear translation cache to ensure changes take effect
		clear_translation_cache(language_code)
		
		if total_updates > 0:
			return {
				"status": "success",
				"message": _("Translation updated across {0} files").format(total_updates),
				"updated_files": updated_files,
				"total_updates": total_updates
			}
		else:
			return {
				"status": "info",
				"message": _("No files contained the source text '{0}'").format(source_text),
				"updated_files": [],
				"total_updates": 0
			}
			
	except Exception as e:
		frappe.log_error(f"Error updating translation across files: {str(e)}", "Bulk Translation Update Error")
		return {
			"status": "error",
			"message": _("Error updating translation: {0}").format(str(e))
		}