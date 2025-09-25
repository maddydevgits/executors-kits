#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <LiquidCrystal_I2C.h>
#include <MFRC522.h>
#include "HX711.h"

// WiFi credentials
const char* ssid = "ACTFIBERNET";
const char* password = "act12345";

// Server configuration
String serverUrl = "http://192.168.0.107:4002";

// Pin definitions
#define HX711_DOUT_PIN 12    // Data pin for HX711
#define HX711_SCK_PIN 13     // Clock pin for HX711
#define RFID_SS_PIN 5      // Slave Select pin for RFID
#define RFID_RST_PIN 4     // Reset pin for RFID

// Initialize components
HX711 scale;
MFRC522 mfrc522(RFID_SS_PIN, RFID_RST_PIN);
LiquidCrystal_I2C lcd(0x27, 16, 2);  // I2C address, columns, rows

// Global variables
String lastRfidTag = "";
float lastWeight = 0.0;
unsigned long lastUpdate = 0;
const unsigned long updateInterval = 5000;  // Update every 5 seconds

void setup() {
  Serial.begin(115200);

  // Initialize LCD
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Fridge Tracker");
  lcd.setCursor(0, 1);
  lcd.print("Initializing...");

  // Initialize RFID
  SPI.begin();
  mfrc522.PCD_Init();

  // Initialize weight sensor
  scale.begin(HX711_DOUT_PIN, HX711_SCK_PIN);
  scale.set_scale(2280.f);  // Calibration factor - adjust as needed
  scale.tare();             // Reset scale to zero

  // Connect to WiFi
  WiFi.begin(ssid, password);
  lcd.setCursor(0, 1);
  lcd.print("Connecting WiFi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.println("Connecting to WiFi...");
    lcd.print(".");
  }

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("WiFi Connected!");
  lcd.setCursor(0, 1);
  lcd.print(WiFi.localIP());

  delay(2000);

  Serial.println("Connected to WiFi");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  // Check for RFID tag
  if (mfrc522.PICC_IsNewCardPresent() && mfrc522.PICC_ReadCardSerial()) {
    String rfidTag = "";
    for (byte i = 0; i < mfrc522.uid.size; i++) {
      rfidTag += String(mfrc522.uid.uidByte[i], HEX);
    }
    rfidTag.toUpperCase();

    Serial.println("RFID Tag detected: " + rfidTag);

    // Send RFID scan to server
    sendRfidScan(rfidTag);

    // Update display
    updateDisplay(rfidTag, "Scanning...");

    mfrc522.PICC_HaltA();
    mfrc522.PCD_StopCrypto1();
  }

  // Read weight sensor
  if (scale.is_ready()) {
    float weight = scale.get_units(5);  // Get average of 5 readings

    if (abs(weight - lastWeight) > 0.01) {  // Only update if weight changed significantly
      lastWeight = weight;

      if (lastRfidTag != "") {
        // Send weight update to server
        sendWeightUpdate(lastRfidTag, weight);

        // Update display
        updateDisplay(lastRfidTag, String(weight) + " kg");
      }
    }
  }

  // Periodic dashboard data fetch
  if (millis() - lastUpdate > updateInterval) {
    fetchDashboardData();
    lastUpdate = millis();
  }

  delay(100);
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

      // Parse response
      DynamicJsonDocument responseDoc(1024);
      deserializeJson(responseDoc, response);

      if (responseDoc["success"]) {
        String itemName = responseDoc["item_name"];
        updateDisplay(rfidTag, itemName + " " + String(weight) + "kg");
      }
    } else {
      Serial.println("Weight update failed: " + String(httpResponseCode));
    }

    http.end();
  }
}

void sendRfidScan(String rfidTag) {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(serverUrl + "/api/rfid_scan");
    http.addHeader("Content-Type", "application/json");

    DynamicJsonDocument doc(1024);
    doc["rfid_tag"] = rfidTag;

    String jsonString;
    serializeJson(doc, jsonString);

    int httpResponseCode = http.POST(jsonString);

    if (httpResponseCode > 0) {
      String response = http.getString();
      Serial.println("RFID scan response: " + response);

      // Parse response
      DynamicJsonDocument responseDoc(1024);
      deserializeJson(responseDoc, response);

      if (responseDoc["success"]) {
        JsonObject item = responseDoc["item"];
        String itemName = item["name"];
        int daysUntilExpiry = item["days_until_expiry"];

        lastRfidTag = rfidTag;

        // Update display with item info
        String status = itemName;
        if (daysUntilExpiry < 0) {
          status += " EXPIRED!";
        } else if (daysUntilExpiry <= 3) {
          status += " Expires in " + String(daysUntilExpiry) + " days";
        } else {
          status += " " + String(daysUntilExpiry) + " days left";
        }

        updateDisplay(rfidTag, status);
      } else {
        updateDisplay(rfidTag, "Item not found");
      }
    } else {
      Serial.println("RFID scan failed: " + String(httpResponseCode));
    }

    http.end();
  }
}

void fetchDashboardData() {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(serverUrl + "/api/dashboard_data");

    int httpResponseCode = http.GET();

    if (httpResponseCode > 0) {
      String response = http.getString();
      Serial.println("Dashboard data: " + response);

      // Parse response
      DynamicJsonDocument doc(1024);
      deserializeJson(doc, response);

      int totalItems = doc["total_items"];
      int expiringSoon = doc["expiring_soon"];
      int expired = doc["expired"];

      // Update display with summary
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Items: " + String(totalItems));
      lcd.setCursor(0, 1);
      lcd.print("Expiring: " + String(expiringSoon));

      // Show expiring items
      JsonArray expiringItems = doc["expiring_items"];
      if (expiringItems.size() > 0) {
        delay(2000);
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("Expiring Soon:");

        for (int i = 0; i < min((int)expiringItems.size(), 3); i++) {
          JsonObject item = expiringItems[i];
          String itemName = item["name"];
          int daysLeft = item["days_until_expiry"];

          lcd.setCursor(0, 1);
          lcd.print(itemName.substring(0, 12));
          delay(1500);
        }
      }
    } else {
      Serial.println("Dashboard data fetch failed: " + String(httpResponseCode));
    }

    http.end();
  }
}

void updateDisplay(String rfidTag, String status) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Tag: " + rfidTag.substring(0, 8));
  lcd.setCursor(0, 1);
  lcd.print(status.substring(0, 16));
}

// Calibration function - call this in setup() if needed
void calibrateScale() {
  Serial.println("Calibrating scale...");
  Serial.println("Place a known weight on the scale");
  delay(5000);

  float reading = scale.get_units(10);
  float calibrationFactor = reading / 1.0;  // Replace 1.0 with your known weight

  Serial.println("Calibration factor: " + String(calibrationFactor));
  scale.set_scale(calibrationFactor);
  scale.tare();

  Serial.println("Calibration complete!");
}
