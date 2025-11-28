# boot.py
import network
import utime
import ntptime

import neopixel
import machine
import time

import json

from umqtt.simple import MQTTClient

p=machine.Pin(32)
np=neopixel.NeoPixel(p, 1)


class Config:
    mqtt_server = "test.mosquitto.org"
    mqtt_port = 1883
    valid = False
    counter_topic = b"horrible/horrible/counter"
    led_topic = b"terrible/terrible/led"
    def __init__(self):
        try:
            with open('wlan_settings.json','rb') as f:
                wifi_config = json.loads(f.read())
                self.wifi_essid = wifi_config['essid']
                self.wifi_password = wifi_config['password']
                self.valid = True
        except OSError as e:
            print("Cannot find WLAN settings, run setup_wlan(essid, password) by console. \n%s"%e)
        except ValueError as e:
            print("Cannot parse wlan_settings file. run setup_wlan again.\n%s"%e)
        except KeyError as e:
            print("Cannot parse wlan_settings file. run setup_wlan again.\n%s"%e)

def setup_wlan(essid, password):
    with open('wlan_settings.json','wb') as f:
        f.write(json.dumps({"essid":essid,"password":password}))
    print("Stored WLAN configuration.")
            
    
config = Config()

from machine import Pin


def do_connect(config):
    if not config.valid:
        return False
    sta_if = network.WLAN(network.STA_IF)
    start = utime.time()
    timed_out = False

    if not sta_if.isconnected():
        print('connecting to network...')
        sta_if.active(True)
        sta_if.connect(config.wifi_essid, config.wifi_password)
        while not sta_if.isconnected() and \
            not timed_out:        
            if utime.time() - start >= 20:
                timed_out = True
            else:
                pass

    if sta_if.isconnected():
        ntptime.settime()
        print('network config:', sta_if.ifconfig())
    else: 
        print('internet not available')

    return not timed_out

def set_rgb(r,g,b):
    np[0] = (r,g,b)
    np.write()

def mqtt_callback(topic, msg):
    if topic == config.led_topic:
        print("Message for led_topic: %s"%msg)
        if len(msg) == 6:
            try:            
                r, g, b = [int(msg[2*i:2*(i+1)],16) for i in range(3)]
                set_rgb(r,g,b)
            except ValueError as e:
                print(e)
        
def serve_umqtt(client):
    count = 100
    client.publish(config.counter_topic, b'%d'%count)
    count += 1
    print("published %d"%count)
    while True:
        # nonblocking client.check_msg()
        client.wait_msg() # blocking
        client.publish(config.counter_topic, b'%d'%count)
        count += 1
        print("published %d"%count)
                   

def main():
    set_rgb(0,0,0)
    connected = do_connect(config)
    if connected:
        set_rgb(0,100,0)
        time.sleep(1)
        set_rgb(0,0,0)
        client = MQTTClient("stuckenborstel_radepriem", config.mqtt_server, port=config.mqtt_port)
        client.set_callback(mqtt_callback)
        client.connect()
        client.subscribe(config.led_topic)
        serve_umqtt(client)
        client.disconnect()
    else:
        set_rgb(200,0,0)
        

main()
