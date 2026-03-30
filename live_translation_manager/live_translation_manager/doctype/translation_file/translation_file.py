import frappe
import csv
import os
from frappe.model.document import Document
from frappe.utils import now, get_files_path
import io

class TranslationFile(Document):
	def before_save(self):
		"""Set created_by_user and validate file"""
		if not self.created_by_user:
			self.created_by_user = frappe.session.user
		
		if self.translation_file:
			self.validate_csv_file()
			self.count_translations()
		
		self.last_updated = now()
	
	def validate_csv_file(self):
		"""Validate that the uploaded file is a valid CSV with proper format"""
		if not self.translation_file:
			return
		
		try:
			file_path = frappe.get_doc("File", {"file_url": self.translation_file}).get_full_path()
			with open(file_path, 'r', encoding='utf-8') as file:
				csv_reader = csv.reader(file)
				row_count = 0
				for row in csv_reader:
					row_count += 1
					if len(row) < 2:
						frappe.throw(f"Invalid CSV format at row {row_count}. Each row must have at least 2 columns (source, translation).")
					if row_count > 10000:  # Limit check for performance
						break
		except Exception as e:
			frappe.throw(f"Error reading CSV file: {str(e)}")
	
	def count_translations(self):
		"""Count the number of translations in the CSV file"""
		if not self.translation_file:
			self.total_translations = 0
			return
		
		try:
			file_path = frappe.get_doc("File", {"file_url": self.translation_file}).get_full_path()
			with open(file_path, 'r', encoding='utf-8') as file:
				csv_reader = csv.reader(file)
				self.total_translations = sum(1 for row in csv_reader if len(row) >= 2 and row[0].strip() and row[1].strip())
		except Exception as e:
			frappe.log_error(f"Error counting translations: {str(e)}")
			self.total_translations = 0
	
	def apply_translations(self):
		"""Apply translations from this file to the system"""
		if not self.translation_file or self.status != "Active":
			frappe.throw("Translation file must be active to apply translations")
		
		try:
			# Get the app's translation directory
			app_path = frappe.get_app_path("live_translation_manager")
			translations_dir = os.path.join(app_path, "translations")
			
			# Create translations directory if it doesn't exist
			if not os.path.exists(translations_dir):
				os.makedirs(translations_dir)
			
			# Copy the uploaded file to the app's translations directory
			source_file_path = frappe.get_doc("File", {"file_url": self.translation_file}).get_full_path()
			target_file_path = os.path.join(translations_dir, f"{self.language_code}.csv")
			
			# Read source file and write to target with proper encoding
			with open(source_file_path, 'r', encoding='utf-8') as source:
				with open(target_file_path, 'w', encoding='utf-8', newline='') as target:
					target.write(source.read())
			
			# Clear translation cache
			frappe.cache().delete_key(f'lang_{self.language_code}')
			frappe.cache().delete_key('bootinfo')
			
			# Update applied_on timestamp
			self.applied_on = now()
			self.save()
			
			frappe.msgprint(f"Translations applied successfully. {self.total_translations} translations loaded.")
			
		except Exception as e:
			frappe.log_error(f"Error applying translations: {str(e)}")
			frappe.throw(f"Error applying translations: {str(e)}")

@frappe.whitelist()
def apply_translation_file(name):
	"""Apply a specific translation file"""
	doc = frappe.get_doc("Translation File", name)
	doc.apply_translations()
	return {"status": "success", "message": "Translations applied successfully"}

@frappe.whitelist()
def get_translation_stats():
	"""Get statistics about translation files"""
	stats = frappe.db.sql("""
		SELECT 
			status,
			COUNT(*) as count,
			SUM(total_translations) as total_translations
		FROM `tabTranslation File`
		GROUP BY status
	""", as_dict=True)
	
	return stats