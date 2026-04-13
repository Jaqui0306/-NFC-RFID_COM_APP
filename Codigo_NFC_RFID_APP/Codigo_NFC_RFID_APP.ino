#include <SPI.h>              // Librería para comunicación SPI
#include <Adafruit_PN532.h>  // Librería del lector NFC PN532
#include <ESP32Servo.h>      // Librería para controlar servos con ESP32

// PINES PN532
#define SS   4     
#define SCK  14    
#define MISO 12    
#define MOSI 13   

// LED RGB (ANODO COMUN)
#define RED_PIN   9
#define GREEN_PIN 10
#define BLUE_PIN  11

// SERVO
#define SERVO_PIN 5   // Pin donde está conectado el servo
Servo puerta;        // Objeto servo llamado "puerta"

// Crear objeto PN532 usando SPI
Adafruit_PN532 nfc(SS);

// UID válido (tarjeta autorizada)
uint8_t tarjetaValida[] = {0xF7, 0xB8, 0x16, 0x07};

// FUNCION PARA COMPARAR UID 
bool compararUID(uint8_t *uid, uint8_t *valido, uint8_t length) {
  for (int i = 0; i < length; i++) {
    if (uid[i] != valido[i]) return false; 
  }
  return true; 
}

//  FUNCIONES LED (ANODO COMUN) 
void colorRojo() {
  digitalWrite(RED_PIN, LOW);    // Enciende rojo
  digitalWrite(GREEN_PIN, HIGH); // Apaga verde
  digitalWrite(BLUE_PIN, HIGH);  // Apaga azul
}
void colorVerde() {
  digitalWrite(RED_PIN, HIGH);   // Apaga rojo
  digitalWrite(GREEN_PIN, LOW);  // Enciende verde
  digitalWrite(BLUE_PIN, HIGH);  // Apaga azul
}

void colorAzul() {
  digitalWrite(RED_PIN, HIGH);   // Apaga rojo
  digitalWrite(GREEN_PIN, HIGH); // Apaga verde
  digitalWrite(BLUE_PIN, LOW);   // Enciende azul
}
//  MOVIMIENTO SUAVE DEL SERVO 
void abrirPuerta() {
  for (int i = 0; i <= 90; i++) { // Va de 0° a 90°
    puerta.write(i);
    delay(10); 
  }
}
void cerrarPuerta() {
  for (int i = 90; i >= 0; i--) { // Regresa de 90° a 0°
    puerta.write(i);
    delay(10);
  }
}
void setup() {
  Serial.begin(115200); // Inicializa comunicación serial
  Serial.println("Iniciando sistema...");
  // Inicializar SPI y lector NFC
  SPI.begin(SCK, MISO, MOSI, SS);
  nfc.begin();

  // Verificar si el PN532 está conectado
  if (!nfc.getFirmwareVersion()) {
    Serial.println("No se encontró PN532");
    while (1); // Se queda detenido si no detecta el módulo
  }

  Serial.println("PN532 detectado");
  nfc.SAMConfig(); // Configura el módulo NFC

  // Configurar pines del LED como salida
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);

  // Configuración del servo para ESP32
  puerta.setPeriodHertz(50);           // Frecuencia estándar de servo (50 Hz)
  puerta.attach(SERVO_PIN, 500, 2400); // Rango de pulsos
  puerta.write(0);                     // Posición inicial (puerta cerrada)
  // Estado inicial: LED azul (esperando tarjeta)
  colorAzul();
}
void loop() {
  uint8_t uid[7];      // Arreglo para guardar UID leído
  uint8_t uidLength;   // Longitud del UID

  // Detecta si hay una tarjeta NFC
  if (nfc.readPassiveTargetID(PN532_MIFARE_ISO14443A, uid, &uidLength)) {

    Serial.println("\nTarjeta detectada");

    // Imprime el UID en monitor serial
    Serial.print("UID: ");
    for (int i = 0; i < uidLength; i++) {
      Serial.print(uid[i], HEX);
      Serial.print(" ");
    }
    Serial.println();

    // Verifica si la tarjeta es válida
    if (compararUID(uid, tarjetaValida, uidLength)) {
      Serial.println("ACCESO PERMITIDO");
      colorVerde(); 
      abrirPuerta();   // Abre la puerta suavemente
      delay(3000);     
      cerrarPuerta();  
    } else {
      Serial.println("ACCESO DENEGADO");
      colorRojo(); 
      delay(3000);
    }

    // Regresa a estado de espera
    colorAzul();
    delay(1000);
  }
}
