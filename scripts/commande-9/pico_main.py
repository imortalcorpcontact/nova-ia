from machine import Pin
from time import sleep
# Boutons GP0-GP8, raccordés à GND (Pull-up interne).
buttons=[Pin(i,Pin.IN,Pin.PULL_UP) for i in range(9)]
previous=[1]*9
print('COMMAND-9 READY')
while True:
 for index,b in enumerate(buttons):
  current=b.value()
  if previous[index]==1 and current==0:
   sleep(.03)
   if b.value()==0: print('CMD:{}'.format(index+1))
  previous[index]=current
 sleep(.01)
