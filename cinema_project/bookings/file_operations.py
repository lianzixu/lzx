import json
import os
from datetime import datetime
from django.conf import settings


class BookingFileManager:
    """Booking file operation manager"""

    def __init__(self):
        self.data_dir = os.path.join(settings.BASE_DIR, 'data')
        self.booking_file = os.path.join(self.data_dir, 'bookings.json')
        self._ensure_directory_exists()

    def _ensure_directory_exists(self):
        """Ensure the data directory exists"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def _ensure_file_exists(self):
        """Ensure the data file exists"""
        if not os.path.exists(self.booking_file):
            with open(self.booking_file, 'w', encoding='utf-8') as f:
                json.dump([], f)

    def _read_data(self):
        """Read all data"""
        self._ensure_file_exists()
        with open(self.booking_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _write_data(self, data):
        """Write data"""
        with open(self.booking_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

    def save_booking(self, booking_data):
        """Save a booking record"""
        data = self._read_data()

        # Generate ID
        if data:
            new_id = max(item['id'] for item in data) + 1
        else:
            new_id = 1

        booking_data['id'] = new_id
        booking_data['booking_time'] = datetime.now().isoformat()
        data.append(booking_data)
        self._write_data(data)
        return booking_data

    def update_booking(self, booking_id, booking_data):
        """Update a booking record"""
        data = self._read_data()
        for item in data:
            if item['id'] == booking_id:
                item.update(booking_data)
                item['id'] = booking_id  # Ensure the ID remains unchanged
                self._write_data(data)
                return item
        return None

    def delete_booking(self, booking_id):
        """Delete a booking record"""
        data = self._read_data()
        for i, item in enumerate(data):
            if item['id'] == booking_id:
                deleted_item = data.pop(i)
                self._write_data(data)
                return deleted_item
        return None

    def find_booking_by_id(self, booking_id):
        """Find a booking record by ID"""
        data = self._read_data()
        for item in data:
            if item['id'] == booking_id:
                return item
        return None

    def search_bookings(self, **filters):
        """Search booking records by criteria"""
        data = self._read_data()
        results = data

        for field, value in filters.items():
            if value is not None:
                if field == 'customer_name' and value:
                    results = [item for item in results if value.lower() in item.get('customer_name', '').lower()]
                elif field == 'customer_phone' and value:
                    results = [item for item in results if value in item.get('customer_phone', '')]
                elif field == 'status' and value:
                    results = [item for item in results if item.get('status') == value]

        return results