/*
 * ESP32 Configuration File for Fridge Tracker
 * Update these values according to your setup
 */

// WiFi Configuration
#define WIFI_SSID "YOUR_WIFI_SSID"
#define WIFI_PASSWORD "YOUR_WIFI_PASSWORD"

// Server Configuration
#define SERVER_IP "192.168.1.100"  // Replace with your Flask server IP
#define SERVER_PORT 5000
#define SERVER_URL "http://" SERVER_IP ":" STRINGIFY(SERVER_PORT)

// Hardware Pin Configuration
#define HX711_DOUT_PIN 4    // Data pin for HX711
#define HX711_SCK_PIN 5     // Clock pin for HX711
#define RFID_SS_PIN 21      // Slave Select pin for RFID
#define RFID_RST_PIN 22     // Reset pin for RFID

// LCD Configuration
#define LCD_I2C_ADDRESS 0x27  // I2C address of LCD (usually 0x27 or 0x3F)
#define LCD_COLUMNS 16
#define LCD_ROWS 2

// Sensor Configuration
#define WEIGHT_CALIBRATION_FACTOR 2280.0  // Adjust based on your load cell
#define WEIGHT_THRESHOLD_CHANGE 0.01      // Minimum weight change to trigger update
#define UPDATE_INTERVAL 5000              // Update interval in milliseconds

// RFID Configuration
#define RFID_TIMEOUT 1000                 // RFID read timeout in milliseconds

// Display Configuration
#define DISPLAY_SCROLL_DELAY 1500         // Delay between scrolling items
#define MAX_DISPLAY_ITEMS 3               // Maximum items to display

// Debug Configuration
#define DEBUG_MODE true                   // Enable/disable debug output
#define DEBUG_SERIAL_BAUD 115200          // Serial baud rate for debug

// Helper macros
#define STRINGIFY(x) #x
#define CONCAT(x, y) x ## y
