from Tkinter import *
import random



class session(object):
    def __init__(self,STARTING_TIME = 60,STARTING_TIME_QUESTION = 10):
        self.STARTING_TIME = STARTING_TIME
        self.STARTING_TIME_QUESTION = STARTING_TIME_QUESTION
        self.answer = [0,0,0,0]
        self.score = 0
        self.penalty = 5
        self.points = 10
        self.elpsed_time
        self.app_Timer = [0,0,0]
        self.refreshApp = []
        self.root = 0
        self.top_frame,self.center,self.btm_frame = 0,0,0
        self.setup()
        dynamic_widget = []

    def setup():
        self.root = Tk()
        self.root.title('Training Model')
        self.root.geometry('{}x{}'.format(460, 350))
        self.root.wm_iconbitmap('favicon.ico')

        # create all of the main containers
        self.top_frame = Frame(root, bg='cyan', width=450, height=50, pady=3)
        self.center = Frame(root, bg='gray', width=450, height=40, padx=3, pady=3)
        self.btm_frame = Frame(root, bg='white', width=450, height=45, pady=3)
        

        #layout all of the main containers
        root.grid_rowconfigure(1, weight=1)
        root.grid_columnconfigure(0, weight=1)

        top_frame.grid(row=0, sticky="nsew")
        center.grid(row=1, sticky="news")
        btm_frame.grid(row=3, sticky="nsew")
        
  
        #currentTime = STARTING_TIME - elpsed_time
        # create the widgets for the top frame
        model_label = Label(top_frame, text='Training Model ', bg = 'cyan')
        time_label = Label(top_frame, text='Time Left: 00', bg = 'cyan' ,font = 45)
        score_label = Label(top_frame, text='Current Score: 00' ,bg = 'cyan',font = 45)


        # layout the widgets in the top frame
        model_label.grid(row=0, columnspan=3)
        time_label.grid(row=1, column=0)
        score_label.grid(row=1, column=2)
            
        # create the center widgets
        self.center.grid_rowconfigure(0, weight=1)
        self.center.grid_columnconfigure(0, weight=1)
        self.center.grid_columnconfigure(1, weight=1)
        self.center.grid_columnconfigure(2, weight=1)
        ctr_left = Frame(center, bg='blue', width=250, height=250)
        colourTest(ctr_left)
        ctr_mid = Frame(center, bg='yellow', width=250, height=250)
        mathApp(ctr_mid)
        ctr_right = Frame(center, bg='green', width=250, height=250)
        memoryApp(ctr_right)

        ctr_left.grid(row=0, column=0, sticky="nesw")
        ctr_mid.grid(row=0, column=1, sticky="nesw")
        ctr_right.grid(row=0, column=2, sticky="nesw")


        updateAfterTime()
        root.mainloop()

    def updateAfterTime(self):
        #decrease main timer
        time_label.after(100,self.updateAfterTime)
        colourCheckState()
        self.elpsed_time = self.elpsed_time + 1
        currentTime = self.STARTING_TIME - self.elpsed_time*0.1
        if (currentTime <0):
            currentTime = 0 
        time_label.config(text = 'Time Left: %d'%currentTime)
      
        #decrease timer for each question
        self.app_Timer[0].updateTimer()
        self.app_Timer[1].updateTimer()
        self.app_Timer[2].updateTimer()
        if (self.app_Timer[1].TIMEUP):
            self.refreshApp.append("Math")
            score = score - penalty
        if (self.app_Timer[2].TIMEUP):
            self.refreshApp.append("Memory")
            self.score = self.score- self.penalty
        #update score
        score_label.config(text = 'Current Score: %d'%score)
        #end if timer ended
          #next question if completed
        if ("Colour" in self.refreshApp):
            colourTest(ctr_left)
            app_Timer[0].resetTimer()
            self.refreshApp.remove("Colour")
        if ("Math" in self.refreshApp):
            mathApp(ctr_mid)
            self.app_Timer[1].resetTimer()
            self.refreshApp.remove("Math")
        if ("Memory" in refreshApp):
            memoryApp(ctr_right)
            self.app_Timer[2].resetTimer()
            self.refreshApp.remove("Memory")
            return 1
        return 0
    
answer = [0,0,0,0]
paneHeight = 30
score = 0
penalty = 5
points = 10
#refreshApp = {Colour,Math,Memory}
refreshApp = []
Cmsg = []
app_Timer = [0,0,0]
import gui
def updateAfterTime():
    global elpsed_time
    global STARTING_TIME
    global app_Timer
    global score
    global penalty
    #decrease main timer
    time_label.after(100,updateAfterTime)
    colourCheckState()
    elpsed_time = elpsed_time + 1
    currentTime = STARTING_TIME - elpsed_time*0.1
    if (currentTime <0):
        currentTime = 0 
    time_label.config(text = 'Time Left: %d'%currentTime)
  
    #decrease timer for each question
    app_Timer[0].updateTimer()
    app_Timer[1].updateTimer()
    app_Timer[2].updateTimer()
    if (app_Timer[1].TIMEUP):
        refreshApp.append("Math")
        score = score - penalty
    if (app_Timer[2].TIMEUP):
        refreshApp.append("Memory")
        score = score- penalty
    #update score
    score_label.config(text = 'Current Score: %d'%score)
    #end if timer ended
      #next question if completed
    if ("Colour" in refreshApp):
        colourTest(ctr_left)
        app_Timer[0].resetTimer()
        refreshApp.remove("Colour")
    if ("Math" in refreshApp):
        mathApp(ctr_mid)
        app_Timer[1].resetTimer()
        refreshApp.remove("Math")
    if ("Memory" in refreshApp):
        memoryApp(ctr_right)
        app_Timer[2].resetTimer()
        refreshApp.remove("Memory")
        return 1
    return 0



class Timer(object):
    def __init__(self,widget , STARTING_TIME_QUESTION = 10):
        self.STARTING_TIME_QUESTION = 10    
        self.elpsed_time = 0
        self.TIMEUP = False
        self.currentTime= 100
        self.widget = widget

    def updateTimer(self):


        self.elpsed_time = self.elpsed_time + 1
        self.currentTime = self.STARTING_TIME_QUESTION - self.elpsed_time*0.1
        self.checkTimer()
        self.widget.config(text = 'Time Left: %d'%self.currentTime)
        return 0

    def checkTimer(self): 
        if (self.currentTime <= 0):
            self.elpsed_time = 0
            self.currentTime = 0
            self.TIMEUP = True
        return self.TIMEUP
    
    def resetTimer(self):

        self.elpsed_time = 0
        self.TIMEUP = False

        
class colourClass():
    def __init__(self):
        self.colour = ["red", "black", "green", "blue",  "yellow"]
        self.gui()
    def gui(self):
       r1 = random.randrange(0,len(colour)) # word1
       r2 = random.randrange(0,len(colour)) # colour of word1
       r3 = random.randrange(0,len(colour)) # word2 
       r4 = random.randrange(0,len(colour)) #color of word2
       print(colour[r1],colour[r2],colour[r3],colour[r4])
       #Create all of the main containers
       top_frame = Frame(mid, bg='cyan', height=40, pady=3)
       center = Frame(mid, bg='gray', height=40, padx=3, pady=3)
       btm_frame = Frame(mid, bg='white',  height=40, pady=3)    
       top_frame.grid(row=0, sticky="nsew")
       center.grid(row=1, sticky="news")
       btm_frame.grid(row=2, sticky="nsew")
       top_frame.columnconfigure(0,weight = 1)
       center.columnconfigure(0,weight=1)
       mid.rowconfigure(0, weight = 3)
       mid.rowconfigure(1, weight = 20)
       mid.rowconfigure(2, weight = 1)
       mid.columnconfigure(0,weight = 1)
       #Text Widget
       text1 = Text(top_frame,fg = colour[r2],font = 30, height=1,width = 10,spacing1 = 5)
       text1.tag_configure("center", justify = 'center')
       text2 = Text(top_frame,fg = colour[r4],font = 30, height=1, width = 10, spacing1 = 5)
       text2.tag_configure("center", justify = 'center')
       text1.insert(END,colour[r1],"center")
       text2.insert(END,colour[r3],"center")
       text1.config(state=DISABLED)
       text2.config(state = DISABLED)
       #Label and Listbox Widget
       L1 = Label(top_frame, text="Word 1: ",bg = 'cyan',font = 40)
       L2 = Label(top_frame, text="Word 2: ",bg = 'cyan', font = 40)
       L3 = Label(center, text="Word 1: ",bg = 'grey', font = 40)
       L4 = Label(center, text="Word 2: ",bg = 'grey', font = 40)
       Lb1= Listbox(center, height = len(colour) + 1, font = 20 , selectmode = 'SINGLE')
       Lb2= Listbox(center, height = len(colour) + 1, font = 20, selectmode = 'SINGLE' )
       timeL = Label(btm_frame, text="Time Left:00 ",bg = 'white',font = 40)
       Timer1 = Timer(timeL)
       app_Timer[0] = Timer1 
       for x in range(len(colour)):
          Lb1.insert(x,colour[x])
          Lb2.insert(x,colour[x])
        #inserting widget
       L1.grid(row = 0, column = 0)
       L2.grid(row = 1, column = 0)
       text1.grid(row  = 0,sticky = "nesw",column = 1)
       text2.grid(row = 1,sticky = "nesw", column = 1)
       L3.grid(row = 0, column = 0,sticky = "nesw") 
       Lb1.grid(row = 1, column = 0,sticky = "nesw")
       L4.grid(row = 2, column = 0,sticky = "nesw")
       Lb2.grid(row = 3, column = 0,sticky = "nesw")
       timeL.pack()
       s1 = -1
       s2 = -1
       end = True
       answer[0] = r2
       answer[1] = r4
       #setting up event
       Lb1.bind("<Double-Button-1>",OnDoubleL1)
       Lb2.bind("<Double-Button-1>",OnDoubleL2)
     
        

def colourTest(mid):
    #setting up global variables
   global answer
   global Cmsg
   global app_Timer 
   colour = ["red", "black", "green", "blue",  "yellow"]

    #setting up random colours
   r1 = random.randrange(0,len(colour)) # word1
   r2 = random.randrange(0,len(colour)) # colour of word1
   r3 = random.randrange(0,len(colour)) # word2 
   r4 = random.randrange(0,len(colour)) #color of word2
   print(colour[r1],colour[r2],colour[r3],colour[r4])
   #Create all of the main containers
   top_frame = Frame(mid, bg='cyan', height=40, pady=3)
   center = Frame(mid, bg='gray', height=40, padx=3, pady=3)
   btm_frame = Frame(mid, bg='white',  height=40, pady=3)    
   top_frame.grid(row=0, sticky="nsew")
   center.grid(row=1, sticky="news")
   btm_frame.grid(row=2, sticky="nsew")

   top_frame.columnconfigure(0,weight = 1)
   center.columnconfigure(0,weight=1)
   mid.rowconfigure(0, weight = 3)
   mid.rowconfigure(1, weight = 20)
   mid.rowconfigure(2, weight = 1)
   mid.columnconfigure(0,weight = 1)


   #Text Widget
   text1 = Text(top_frame,fg = colour[r2],font = 30, height=1,width = 10,spacing1 = 5)
   text1.tag_configure("center", justify = 'center')
   text2 = Text(top_frame,fg = colour[r4],font = 30, height=1, width = 10, spacing1 = 5)
   text2.tag_configure("center", justify = 'center')
   text1.insert(END,colour[r1],"center")
   text2.insert(END,colour[r3],"center")
   text1.config(state=DISABLED)
   text2.config(state = DISABLED)
   #Label and Listbox Widget
   L1 = Label(top_frame, text="Word 1: ",bg = 'cyan',font = 40)
   L2 = Label(top_frame, text="Word 2: ",bg = 'cyan', font = 40)
   L3 = Label(center, text="Word 1: ",bg = 'grey', font = 40)
   L4 = Label(center, text="Word 2: ",bg = 'grey', font = 40)
   Lb1= Listbox(center, height = len(colour) + 1, font = 20 , selectmode = 'SINGLE')
   Lb2= Listbox(center, height = len(colour) + 1, font = 20, selectmode = 'SINGLE' )
   timeL = Label(btm_frame, text="Time Left:00 ",bg = 'white',font = 40)
   Timer1 = Timer(timeL)
   app_Timer[0] = Timer1 
   for x in range(len(colour)):
      Lb1.insert(x,colour[x])
      Lb2.insert(x,colour[x])
    #inserting widget
   L1.grid(row = 0, column = 0)
   L2.grid(row = 1, column = 0)
   text1.grid(row  = 0,sticky = "nesw",column = 1)
   text2.grid(row = 1,sticky = "nesw", column = 1)
   L3.grid(row = 0, column = 0,sticky = "nesw") 
   Lb1.grid(row = 1, column = 0,sticky = "nesw")
   L4.grid(row = 2, column = 0,sticky = "nesw")
   Lb2.grid(row = 3, column = 0,sticky = "nesw")
   timeL.pack()
   s1 = -1
   s2 = -1
   end = True
   answer[0] = r2
   answer[1] = r4
   #setting up event
   Lb1.bind("<Double-Button-1>",OnDoubleL1)
   Lb2.bind("<Double-Button-1>",OnDoubleL2)

   

def OnDoubleL1(event):
   global answer
   global Cmsg
   widget = event.widget
   selection = widget.curselection()
   value = widget.get(selection[0])
   print "selection:", selection, ": '%s'" %value
   if not(selection[0] == answer[0]):
      Cmsg.append("L1_W")
      print "wrong"
      widget.config(bg = 'red') 
      print answer[0]
   else:
      Cmsg.append("L1_C")
      widget.config(bg = 'green')
      colourCheckState()
      print "right"
   
def OnDoubleL2(event):
   global answer
   global Cmsg
   widget = event.widget
   selection = widget.curselection()
   value = widget.get(selection[0])
   print "selection:", selection, ": '%s'" %value
   if not(selection[0] == answer[1]):
      Cmsg.append("L2_W")
      print "wrong"
      print answer[0]
      widget.config(bg = 'red')
   else:
      Cmsg.append("L2_C")
      widget.config(bg = 'green')
      
   colourCheckState()
      

def colourCheckState():
   global Cmsg
   global score
   global refreshApp
   global app_Timer
   if(('L1_W' in Cmsg) or ('L2_W' in Cmsg)) or(app_Timer[0].checkTimer()):
      score = score - penalty
      Cmsg = []
      refreshApp.append("Colour")
   if(('L1_C' in Cmsg) and ('L2_C' in Cmsg)):
      score = score + points
      Cmsg = []
      refreshApp.append("Colour")
      
mathEntry  = 0
def mathFocus(event):
    mathEntry.focus()

def mathApp(mid):
    
   global answer
   global mathEntry
   top_frame = Frame(mid, bg='cyan' ,height=40, pady=3)
   center = Frame(mid, bg='gray', height=40, padx=3, pady=3)
   btm_frame = Frame(mid, bg='white', height=40, pady=3)
   mid.rowconfigure(0, weight = 3)
   mid.rowconfigure(1, weight = 20)
   mid.rowconfigure(2, weight = 1)
   mid.columnconfigure(0,weight = 1)
    

   top_frame.grid(row=0, sticky="news")
   center.grid(row=1, sticky="news")
   btm_frame.grid(row=2, sticky="news")
   
   top_frame.columnconfigure(0, weight = 1)
   center.columnconfigure(0,weight = 1)
   btm_frame.columnconfigure(0,weight = 1)
   
   r1 = random.randrange(1,9)
   r2 = random.randrange(1,9)
   op = random.randrange(1,4)
   if (op==1):
      ans = r1+r2
      eqn = "%d + %d" %(r1,r2)
   elif (op==2):
      ans = r1*r2
      eqn = "%d * %d" %(r1,r2)
   elif( op ==3):
      if (r1>r2):
         ans = r1-r2
         eqn = "%d -  %d" %(r1,r2)
      else:
         ans = r2-r1
         eqn = "%d -  %d" %(r2,r1)
   else:
      ans = r2
      eqn = "%d  /  %d" %(r1*r2,r1)
      
   text1 = Text(top_frame, font = 20, height=1, width=10)
   text1.insert(END,eqn)
   text1.grid(row = 0, column = 0, columnspan = 2,rowspan = 2)
   L1 = Label(center, text="Your answer: ", font = 40)
   timeL = Label(btm_frame, text="Time Left:00 ",bg = 'white',font = 40)
   Timer1 = Timer(timeL)
   app_Timer[1] = Timer1 
   timeL.grid(row =0, column = 0) 
   L1.grid(row = 2, column = 0)
   E1 = Entry(center, bd =5, font =40)
   mathEntry = E1
   E1.grid(row = 2, column = 1)
   answer[2] = ans
   E1.bind("<Return>",OnEnter)
   E1.bind_all("<F2>",mathFocus)


   
def OnEnter(event):
   global answer
   global score
   global refreshApp
   global app_Timer
   widget = event.widget
   value = widget.get()
   if(len(value)>0):
      value = int(value)
      print "current value: %s" %value
      if (not(value == answer[2]) or (app_Timer[1].checkTimer())):
         score = score - penalty
         refreshApp.append("Math")
         print "wrong"
      else:
         score = score + points
         refreshApp.append("Math")
         print "right"

def OnEnterM(event):
   global answer
   global score
   global refreshApp
   global app_Timer
   global memory
   widget = event.widget
   value = widget.get()
   if(len(value)>0):
      value = int(value)
      print "answer: %s" %answer[3]
      print memory
      #if (not(value == answer[3]) or (app_Timer[2].checkTimer())):
      if (not(value == answer[3])):
         score = score - penalty
         refreshApp.append("Memory")
         print "wrong"
      else:
         score = score + points
         refreshApp.append("Memory")
         print "right"
         
def showQ(event):
    global widgetC
    print "showQ"
    for i in range(len(widgetC)-1):
        widgetC[i].config(fg="cyan")
    widgetC[-2].config(fg = "black")
    widgetC[-1].focus()


memory = [0,0,0,0,0,0,0,0,0]
widgetC = [0,0,0,0,0,0,0,0,0,0,0]
def memoryApp(mid):
   #mid = Tkinter.Tk()
   global answer
   global memory
   global widgetC
   top_frame = Frame(mid, bg='cyan' ,height=40, pady=3)
   center = Frame(mid, bg='gray', height=40, padx=3, pady=3)
   btm_frame = Frame(mid, bg='white', height=40, pady=3)
   
   mid.rowconfigure(0, weight = 3)
   mid.rowconfigure(1, weight = 20)
   mid.rowconfigure(2, weight = 1)
   mid.columnconfigure(0,weight = 1)
    

   top_frame.grid(row=0, sticky="news")
   center.grid(row=1, sticky="news")
   btm_frame.grid(row=2, sticky="news")
   
   top_frame.columnconfigure(0, weight = 1)
   top_frame.columnconfigure(1,weight = 1)
   top_frame.columnconfigure(2,weight = 1)
   top_frame.rowconfigure(0,weight = 1)
   top_frame.rowconfigure(1,weight = 1)
   top_frame.rowconfigure(2,weight = 1)
   
   center.columnconfigure(0,weight = 1)
   btm_frame.columnconfigure(0,weight = 1)
   
   
   for i in range(9):
      memory[i]=(random.randrange(0,3))
   for r in range(3):
      for c in range(3):
         widgetC[c+r*3]=Label(top_frame,text = memory[c+r*3], borderwidth = 3, font = 30, bg = 'cyan')
         widgetC[c+r*3].grid(row = r,column =c)
##  top_frame.bind("<space>",memory2nd)
   r2 = random.randrange(2)
   if (r2 == 0):
       r1 = random.randrange(0,3)
       L1 = Label(center, text="How many %d there are: "%r1, fg = 'grey',bg = 'grey', font = 30)
       ans = memory.count(r1)
       answer[-1] = ans
   else:
        r1 = random.randrange(1,10)
        L1 = Label(center, text="What number is at position %d "%r1, fg = 'grey',bg = 'grey', font = 30)
        ans = memory[r1-1]
        answer[-1] = ans
       
   widgetC[-2] = L1
   
   mid.bind_all("<F3>",showQ)
   L1.grid(row = 0, column = 0)
   E2 = Entry(center, bd =5, font = 30)
   widgetC[-1] = E2 
   E2.grid(row = 0 ,column = 1)
   E2.bind("<Return>",OnEnterM)
   timeL = Label(btm_frame, text="Time Left:00 ",bg = 'white',font = 40)
   Timer1 = Timer(timeL)
   app_Timer[2] = Timer1 
   timeL.grid(row =0, column = 0)
   
root = Tk()
root.title('Training Model')
root.geometry('{}x{}'.format(460, 350))
root.wm_iconbitmap('favicon.ico')

# create all of the main containers
top_frame = Frame(root, bg='cyan', width=450, height=50, pady=3)
center = Frame(root, bg='gray', width=450, height=40, padx=3, pady=3)
btm_frame = Frame(root, bg='white', width=450, height=45, pady=3)
btm_frame2 = Frame(root, bg='lavender', width=450, height=60, pady=3)

#layout all of the main containers
root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(0, weight=1)

top_frame.grid(row=0, sticky="nsew")
center.grid(row=1, sticky="news")
btm_frame.grid(row=3, sticky="nsew")
btm_frame2.grid(row=4, sticky="nsew")
#Time Variable
STARTING_TIME = 60
elpsed_time = 0 
#currentTime = STARTING_TIME - elpsed_time
# create the widgets for the top frame
model_label = Label(top_frame, text='Training Model ', bg = 'cyan')
time_label = Label(top_frame, text='Time Left: 00', bg = 'cyan' ,font = 45)
score_label = Label(top_frame, text='Current Score: 00' ,bg = 'cyan',font = 45)


# layout the widgets in the top frame
model_label.grid(row=0, columnspan=3)
time_label.grid(row=1, column=0)
score_label.grid(row=1, column=2)
    
# create the center widgets
center.grid_rowconfigure(0, weight=1)
center.grid_columnconfigure(0, weight=1)
center.grid_columnconfigure(1, weight=1)
center.grid_columnconfigure(2, weight=1)
ctr_left = Frame(center, bg='blue', width=250, height=250)
colourTest(ctr_left)
ctr_mid = Frame(center, bg='yellow', width=250, height=250)
mathApp(ctr_mid)
ctr_right = Frame(center, bg='green', width=250, height=250)
memoryApp(ctr_right)

ctr_left.grid(row=0, column=0, sticky="nesw")
ctr_mid.grid(row=0, column=1, sticky="nesw")
ctr_right.grid(row=0, column=2, sticky="nesw")


updateAfterTime()
root.mainloop()
