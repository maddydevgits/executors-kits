# Fridge Tracker - Smart Expiry Intimator System

A Flask-based web application for tracking fridge items, monitoring expiry dates, and managing inventory with ESP32 integration for weight sensors and RFID readers.

## Features

- **User Authentication**: Secure login and signup system
- **Dashboard**: Overview of all fridge items with expiry status
- **Item Management**: Add, edit, and delete fridge items
- **Expiry Tracking**: Visual indicators for items expiring soon or expired
- **RFID Integration**: Support for RFID tags to identify items
- **Weight Monitoring**: Integration with HX711 load cell sensors
- **ESP32 API**: RESTful API endpoints for ESP32 communication
- **Responsive Design**: Modern UI with Tailwind CSS

## Hardware Components

- **ESP32**: Microcontroller for sensor integration
- **LCD Display**: Shows current fridge status and alerts
- **Weight Sensor**: HX711 load cell for quantity monitoring
- **RFID Reader**: Reads RFID tags attached to items
- **RFID Tags**: Unique identifiers for each item

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd executors
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   python app.py
   ```

5. **Access the application**:
   Open your browser and go to `http://localhost:5000`

## Usage

### Web Interface

1. **Sign Up**: Create a new account or login with existing credentials
2. **Dashboard**: View all items with expiry status and statistics
3. **Add Items**: Add new items with name, quantity, unit, expiry date, RFID tag, and weight threshold
4. **Edit Items**: Update item information as needed
5. **Delete Items**: Remove items that are no longer in the fridge

### ESP32 Integration

The application provides API endpoints for ESP32 integration:

#### Weight Update Endpoint
```http
POST /api/weight_update
Content-Type: application/json

{
    "rfid_tag": "1234567890",
    "weight": 0.5
}
```

#### RFID Scan Endpoint
```http
POST /api/rfid_scan
Content-Type: application/json

{
    "rfid_tag": "1234567890"
}
```

#### Dashboard Data Endpoint
```http
GET /api/dashboard_data
```

## Database Schema

### Users Table
- `id`: Primary key
- `username`: Unique username
- `email`: Unique email address
- `password_hash`: Hashed password
- `created_at`: Account creation timestamp

### Fridge Items Table
- `id`: Primary key
- `name`: Item name
- `quantity`: Current quantity
- `unit`: Unit of measurement (kg, pieces, etc.)
- `expiry_date`: Expiry date
- `added_date`: When item was added
- `rfid_tag`: RFID tag identifier
- `weight_threshold`: Minimum weight for alerts
- `current_weight`: Current weight from sensor
- `user_id`: Foreign key to users table

### RFID Tags Table
- `id`: Primary key
- `tag_id`: Unique RFID tag identifier
- `item_name`: Associated item name
- `description`: Tag description
- `created_at`: Tag creation timestamp

## ESP32 Code Example

Here's a basic example of how to integrate with the ESP32:

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverUrl = "http://YOUR_SERVER_IP:5000";

void setup() {
    Serial.begin(115200);
    WiFi.begin(ssid, password);
    
    while (WiFi.status() != WL_CONNECTED) {
        delay(1000);
        Serial.println("Connecting to WiFi...");
    }
    
    Serial.println("Connected to WiFi");
}

void sendWeightUpdate(String rfidTag, float weight) {
    if (WiFi.status() == WL_CONNECTED) {
        HTTPClient http;
        http.begin(serverUrl + "/api/weight_update");
        http.addHeader("Content-Type", "application/json");
        
        DynamicJsonDocument doc(1024);
        doc["rfid_tag"] = rfidTag;
        doc["weight"] = weight;
        
        String jsonString;
        serializeJson(doc, jsonString);
        
        int httpResponseCode = http.POST(jsonString);
        
        if (httpResponseCode > 0) {
            String response = http.getString();
            Serial.println("Weight update response: " + response);
        }
        
        http.end();
    }
}

void loop() {
    // Your RFID and weight sensor reading code here
    // Example:
    String rfidTag = "1234567890";
    float weight = 0.5; // Read from HX711
    
    sendWeightUpdate(rfidTag, weight);
    delay(5000); // Update every 5 seconds
}
```

## Configuration

### Environment Variables
Create a `.env` file in the project root:
```
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///fridge_tracker.db
```

### ESP32 Configuration
Update the ESP32 code with your:
- WiFi credentials
- Server IP address
- RFID reader pins
- HX711 sensor pins

## API Documentation

### Authentication Required Endpoints
All endpoints except login/signup require authentication via session.

### Public Endpoints
- `GET /` - Redirects to login or dashboard
- `GET /login` - Login page
- `POST /login` - Process login
- `GET /signup` - Signup page
- `POST /signup` - Process signup

### Protected Endpoints
- `GET /dashboard` - Main dashboard
- `GET /add_item` - Add item form
- `POST /add_item` - Process add item
- `GET /edit_item/<id>` - Edit item form
- `POST /edit_item/<id>` - Process edit item
- `GET /delete_item/<id>` - Delete item

### API Endpoints
- `POST /api/weight_update` - Update item weight
- `POST /api/rfid_scan` - Scan RFID tag
- `GET /api/dashboard_data` - Get dashboard data

## Troubleshooting

### Common Issues

1. **Database not created**: Run the application once to create the database
2. **ESP32 connection issues**: Check WiFi credentials and server IP
3. **RFID not working**: Verify RFID reader connections and tag IDs
4. **Weight sensor issues**: Check HX711 connections and calibration

### Debug Mode
Run the application in debug mode:
```bash
export FLASK_DEBUG=1
python app.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue in the repository or contact the development team.
