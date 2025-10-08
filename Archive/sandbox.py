##import Tkinter as tk
##from Tkinter import *
##import tkMessageBox as messagebox
##from Tkinter import Text as Text
##import random
##bg_colour = 'white'
###button_focus = 
##button_abg = '#ADD8E6'
##button_bg = 'blue'
##
##class colourApp(tk.Tk):
##    def __init__(self, *args, **kwargs):
##        tk.Tk.__init__(self, *args, **kwargs)
##        lb = tk.Listbox(self)
##        lb.insert("end","one")
##        lb.insert("end","two")
##        lb.insert("end","three")
##        lb.bind("<Double-Button-1>",self.OnDouble)
##        lb.pack(side ="top", fill ="both", expand = True)
##    def OnDouble(self,event):
##        widget = event.widget
##        selection = widget.curselection()
##        value = widget.get(selection[0])
##        print "selection:", selection, ": '%s'" %value

import threading
from threading import Thread

rocket1 = 0
rocket2 = 0  

def func1():
    global rocket1
    print ('start func1')
    
    while rocket1 < 10:
        rocket1 += 1
        print "function 1: %d\n"%rocket1
    print ('end func1\n')

def func2():
    global rocket2
    print ('start func2')
    while rocket2 < 20:
        print "function 2: %d\n"%rocket2
        rocket2 += 1
    print ('end func2\n')


if __name__ == '__main__':
    Thread(target = func1).start()
    Thread(target = func2).start()
    
# if __name__ == "__main__":
#     app = colourApp()
#     app.mainloop()
##    
##    colour = ["red", "black", "red", "green", "blue",  "yellow"]
##    r1 = random.randrange(0,len(colour))
##    r2 = random.randrange(0,len(colour))
##    r3 = random.randrange(0,len(colour))
##    r4 = random.randrange(0,len(colour))
##    print(colour[r1],colour[r2],colour[r3],colour[r4]) 
##    text1 = Text(mid,fg = colour[r2],font = 20, height=2, width=10)
##    text2 = Text(mid,fg = colour[r4],font = 20, height = 2, width = 10)
##      
##    text1.insert(END,colour[r1])
##    text2.insert(END,colour[r3])
##
##    text1.config(state=DISABLED)
##    text2.config(state = DISABLED)
##    Lb1= Listbox(mid)
##    Lb2=Listbox(mid)
##    for x in range(len(colour)):
##      Lb1.insert(x,colour[x])
##      Lb2.insert(x,colour[x])
##    L1 = Label(mid,text="Colour of the text")
##
##    text1.pack()
##    text2.pack()
##    L1.pack()
##    Lb1.pack(side = LEFT)
##    Lb2.pack(side = RIGHT)
##    s1 = -1
##    s2 = -1
##    end = True
##    print("printing")
##    while (not(end)):
##      #print("Selection")
##      #print (Lb1.curselection())
##      if(len(Lb1.curselection())>0 ):
##         s1 = Lb1.curselection()
##         print(s1)
##      if (s1 >=0):
##         Lb1.activate(s1)
##    mid.mainloop()
