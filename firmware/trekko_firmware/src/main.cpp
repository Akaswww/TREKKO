#include <Arduino.h>
#include <SPI.h>
#include <LoRa.h>
#include <TinyGPS++.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLE2902.h>
#include <atomic>
#ifndef TREKKER_ID
#define TREKKER_ID 1
#endif
// Radio transmission deliberately disabled until antenna, power and local rules verified.
constexpr bool ENABLE_RADIO_TX = false;
constexpr int SOS=27, RED=33, GREEN=25;
TinyGPSPlus gps;
HardwareSerial gpsSerial(2);
BLECharacteristic *tx=nullptr;
std::atomic<bool> connected{false};
bool radioReady=false;
uint32_t lastReport=0, pressedAt=0;
bool pressed=false, fired=false;
class ServerCallbacks: public BLEServerCallbacks {
 void onConnect(BLEServer*) override { connected=true; }
 void onDisconnect(BLEServer* s) override { connected=false; s->startAdvertising(); }
};
void report(const String &s) {
 Serial.println(s);
 // Diagnostic text only; not the encrypted mobile packet protocol.
 if(connected && tx) {
  for(size_t i=0;i<s.length();i+=20) {
   String part=s.substring(i,i+20);
   tx->setValue((uint8_t*)part.c_str(),part.length());
   tx->notify(); delay(15);
  }
 }
}
void setup(){
 Serial.begin(115200);
 pinMode(SOS,INPUT_PULLUP); pinMode(RED,OUTPUT); pinMode(GREEN,OUTPUT);
 gpsSerial.begin(9600,SERIAL_8N1,16,17);
 SPI.begin(18,19,23,5); LoRa.setPins(5,14,26);
 radioReady=LoRa.begin(433E6);
 if(radioReady){ LoRa.setTxPower(2); LoRa.receive(); }
 String deviceName = String("TREKKO-") + TREKKER_ID;
 BLEDevice::init(deviceName.c_str());
 auto server=BLEDevice::createServer(); server->setCallbacks(new ServerCallbacks());
 auto service=server->createService("6e400001-b5a3-f393-e0a9-e50e24dcca9e");
 tx=service->createCharacteristic("6e400003-b5a3-f393-e0a9-e50e24dcca9e",BLECharacteristic::PROPERTY_NOTIFY);
 tx->addDescriptor(new BLE2902()); service->start();
 auto adv=BLEDevice::getAdvertising(); adv->addServiceUUID(service->getUUID()); adv->start();
 Serial.println(radioReady?"LoRa initialized (receive only by default)":"LoRa initialization failed; check wiring");
}
void loop(){
 while(gpsSerial.available()) gps.encode(gpsSerial.read());
 uint32_t now=millis();
 bool fix=gps.location.isValid() && gps.location.age()<5000;
 digitalWrite(GREEN,fix?HIGH:LOW);
 if(digitalRead(SOS)==LOW){
  if(!pressed){pressed=true;pressedAt=now;}
  if(!fired && now-pressedAt>=1500){fired=true;report("SOS BUTTON TEST: local event only; rescue not requested");}
 }else{pressed=false;fired=false;}
 digitalWrite(RED,fired?HIGH:LOW);
 if(radioReady){int n=LoRa.parsePacket(); if(n){String s;while(LoRa.available()){int b=LoRa.read();if(b>=32&&b<=126&&s.length()<234)s+=(char)b;} Serial.printf("Radio RX RSSI=%d SNR=%.1f: %s\n",LoRa.packetRssi(),LoRa.packetSnr(),s.c_str());}}
 if(now-lastReport>=5000){lastReport=now;String s=String("ID=")+TREKKER_ID;
  if(fix){s+=" LAT=";s+=String(gps.location.lat(),6);s+=" LON=";s+=String(gps.location.lng(),6);}else{s+=" GPS=NO_FRESH_FIX";}
  report(s);
  if(ENABLE_RADIO_TX && radioReady){LoRa.beginPacket();LoRa.print(String("TREKKO TEST ID=")+TREKKER_ID);LoRa.endPacket();LoRa.receive();}
 }
 delay(2);
}
