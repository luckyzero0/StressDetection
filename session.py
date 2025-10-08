import utilities as util
from Tkinter import *
import tkMessageBox
import tkFont
import winsound
import random
import os 
from PIL import Image, ImageTk
import platform
import time
import sys
import emotivControl
from multiprocessing import Process
import threading
from threading import Thread
import pandas as pd
from analysis import preprocessing
util.checkIfSRC()
cwd = os.getcwd() + "\\ExperimentalData"
targetLocation = ""
background = ["grey","grey","white"]

class Timer(object):

	"""Summary
		Timer Class

	Attributes:
	    currentTime (int): Variable to store time left
	    elpsed_time (int): Variable to store time elpsed
	    STARTING_TIME_QUESTION (TYPE): Time to countdown from
	    TIMEUP (bool): True if time is up
	    widget (TYPE): To insert text/Label/Entry to show countdown timer
	    #set something from green to red
	"""

	def __init__(self,widget , STARTING_TIME_QUESTION = 10,colour = None):
			if (STARTING_TIME_QUESTION == 0):
				STARTING_TIME_QUESTION = 10 
			self.STARTING_TIME_QUESTION = STARTING_TIME_QUESTION    
			self.elpsed_time = 0
			self.TIMEUP = False
			self.currentTime= 100
			self.widget = widget
			self.colour = colour

	def updateTimer(self):
			self.elpsed_time = self.elpsed_time + 1
			self.currentTime = self.STARTING_TIME_QUESTION - self.elpsed_time*0.1
			if not(self.colour == None):
				R = int(self.elpsed_time*0.1/self.STARTING_TIME_QUESTION*255)
				G = int(self.currentTime/self.STARTING_TIME_QUESTION*255)
				RGB = '#%02x%02x%02x' % (R,G, 0)
				for x in self.colour:
					x.config(bg = RGB)
			ret = self.checkTimer()
			self.widget.config(text = 'Time Left: %d'%self.currentTime)
			return ret

	def checkTimer(self): 
			if (self.currentTime <= 0):
					self.elpsed_time = 0
					self.currentTime = 0
					self.TIMEUP = True
			
			return self.TIMEUP
	
	def resetTimer(self):
			self.elpsed_time = 0
			self.TIMEUP = False

class colourApp():

	"""Colour Question Application
	
	Attributes:
	    answer (list): Local Variable to store the current answers
	    colour (list): Different colour to be used
	    correct (int): -1 to be incorrect, 0 to be no change, 1 to be correct
	    HARD (bol): True: To set to be 2 questions else 1 question
	    message (list): Contains Flag to indicate the state of the question
	    root (TK Frame/Window): input the window or frame to be used for the application
	    STARTING_TIME (int): Time to be inserted into the variable
	    timer (Timer): Creation of timer application
	"""
	
	def __init__(self,root,STARTING_TIME_QUESTION,HARD = True):
			self.colour = ["red", "black", "green", "blue",  "yellow"]
			self.root = root
			self.timer = 0
			self.answer =  [0,0]
			self.message = []
			self.correct = 0 #-1 to be incorrect, 0 to be no change, 1 to be correct
			self.STARTING_TIME = STARTING_TIME_QUESTION
			self.HARD = HARD
			self.gui()
			
	def gui(self):
		r1 = random.randrange(0,len(self.colour)) # word1
		r2 = random.randrange(0,len(self.colour)) # self.colour of word1
		r3 = random.randrange(0,len(self.colour)) # word2 
		r4 = random.randrange(0,len(self.colour)) #color of word2
		#Create all of the main containers
		top_frame = Frame(self.root, bg='grey', height=45, pady=3)
		center = Frame(self.root, bg='gray', height=40, padx=3, pady=3)
		btm_frame = Frame(self.root, bg='grey',  height=40, pady=3)    
		#Setting up the containers to the root		 
		top_frame.grid(row=0, sticky="nsew")
		center.grid(row=1, sticky="news")
		btm_frame.grid(row=2, sticky="nsew")
		#Configuring the weight of containers
		top_frame.columnconfigure(0,weight = 1)
		center.columnconfigure(0,weight=1)
		center.columnconfigure(1,weight = 1)
		btm_frame.columnconfigure(0,weight = 1)
		top_frame.rowconfigure(0,weight = 1)
		btm_frame.rowconfigure(0,weight = 1)
		# center.rowconfigure(0,weight=1)
		
		
		#Configuring the weight of row and column for root
		self.root.rowconfigure(0, weight = 3)
		self.root.rowconfigure(1, weight = 20)
		self.root.rowconfigure(2, weight = 2)
		self.root.columnconfigure(0,weight = 1)

		instruction = "Please select the colour of the word"
		instruction_T = Label(center,fg = 'black',bg = "grey", font = 10,text = instruction)
		timeL = Label(btm_frame, text="Time Left:00 ",bg = 'grey',font = 40)
		self.timer = Timer(timeL,self.STARTING_TIME,[btm_frame,timeL])
		timeL.grid(row =0, column = 0) 
		#Text Widget
		if (self.HARD):
			#Configuration
			# center.rowconfigure(1,weight = 1)
			# center.rowconfigure(2,weight=1)
			# center.rowconfigure(3,weight = 1)
			# center.rowconfigure(4,weight=1)
			# center.rowconfigure(5,weight = 1)
			# btm_frame.rowconfigure(1,weight = 1)
			#Question Widget
		 	text1 = Text(top_frame,fg = self.colour[r2],font = 30, height=1,width = 10,spacing1 = 5)
		 	text1.tag_configure("center", justify = 'center')
		 	text2 = Text(top_frame,fg = self.colour[r4],font = 30, height=1, width = 10, spacing1 = 5)
		 	text2.tag_configure("center", justify = 'center')
		 	text1.insert(END,self.colour[r1],"center")
		 	text2.insert(END,self.colour[r3],"center")
		 	text1.config(state=DISABLED)
		 	text2.config(state = DISABLED)
			 #Label and Listbox Widget
			L1 = Label(top_frame, text="Word 1: ",bg = 'grey',font = 40)
			L2 = Label(top_frame, text="Word 2: ",bg = 'grey', font = 40)
			L3 = Label(center, text="Word 1: ",bg = 'grey', font = 40)
			L4 = Label(center, text="Word 2: ",bg = 'grey', font = 40)
			Lb1= Listbox(center, height = len(self.colour) + 1, font = 20 , selectmode = 'SINGLE')
			Lb2= Listbox(center, height = len(self.colour) + 1, font = 20, selectmode = 'SINGLE' )
			for x in range(len(self.colour)):
				Lb1.insert(x,self.colour[x])
			 	Lb2.insert(x,self.colour[x])
			#inserting widget
			L1.grid(row = 0, column = 0, sticky = "ew")
			L2.grid(row = 1, column = 0,sticky = "ew")
			text1.grid(row  = 0,column = 1,sticky = "ew")
			text2.grid(row = 1, column = 1,sticky = "ew")
			instruction_T.grid(row = 1, column = 0 ,sticky = "ew",columnspan = 2)
			Lb1.bind("<Button-1>",self.OnDoubleL1)
			Lb2.bind("<Button-1>",self.OnDoubleL2)   
			L3.grid(row = 2, column = 0,sticky = "ew",columnspan = 2) 
			Lb1.grid(row = 3, column = 0,sticky = "ew",columnspan = 2)
			L4.grid(row = 4, column = 0,sticky = "ew",columnspan = 2)
			Lb2.grid(row = 5, column = 0,sticky = "ew",columnspan = 2)
			s1 = -1
			s2 = -1
			end = True
			self.answer[0] = r2
			self.answer[1] = r4
		
		else:
			#Creating Question
			# center.rowconfigure(0,weight=1)
			text1 = Text(top_frame,fg = self.colour[r2],font = 30, height=1,width = 10,spacing1 = 5)
			text1.tag_configure("center", justify = 'center')
			text1.insert(END,self.colour[r1],"center")
			text1.config(state=DISABLED)
			# Creating Question
			L1 = Label(top_frame, text="Word 1: ",bg = 'grey',font = 40)
			L3 = Label(center, text="Word 1: ",bg = 'grey', font = 40)
			Lb1= Listbox(center, height = len(self.colour) + 1, font = 20 , selectmode = 'SINGLE')
			for x in range(len(self.colour)):
				Lb1.insert(x,self.colour[x])
				self.answer[0] = r2
				Lb1.bind("<Button-1>",self.OnDoubleL1)
			# Attaching to Window		
			instruction_T.grid(row = 0, column = 0, sticky = 'ew' )		
			L1.grid(row = 0, column = 0)
			text1.grid(row  = 0,sticky = "ew",column = 1)
			L3.grid(row = 1, column = 0,sticky = "ew", columnspan = 2) 
			Lb1.grid(row = 2, column = 0,sticky = "ew")
			 
			 

	def OnDoubleL1(self,event):
		#Double click for entry box 1
		print("double click located")
		widget = event.widget
		selection = widget.curselection()
		value = widget.get(selection[0])
		 
		if not(selection[0] == self.answer[0]):
			self.message.append("L1_W")
			widget.config(bg = 'red') 
				
		else:
			self.message.append("L1_C")
			widget.config(bg = 'green')
			self.colourCheckState()
				
		 
	def OnDoubleL2(self,event):
		#Double click for entry box 2
		print("double click located")
		widget = event.widget
		selection = widget.curselection()
		value = widget.get(selection[0])

		if not(selection[0] == self.answer[1]):
			self.message.append("L2_W")
			
			widget.config(bg = 'red')
		else:
			self.message.append("L2_C")
			widget.config(bg = 'green')
			self.colourCheckState()
			
	def colourCheckState(self):
		if(self.HARD):
			if(('L1_W' in self.message) or ('L2_W' in self.message)):
				self.correct = -1
				self.message = []
					
			if(('L1_C' in self.message) and ('L2_C' in self.message)):
				self.correct = 1
				self.message = []
		else:
			if ('L1_W' in self.message):
				self.correct = -1
				self.message = []
					
			if ('L1_C' in self.message):
				self.correct = 1
				self.message = []
			
class mathApp():

	"""Mathamatic Question Application
	
	Attributes:
	    answer (int): Contains the answer for the question
	    correct (int): -1 = incorrect ; 0 = no change; 1 = correct
	    mathEntry (int): Current Entry value
	    root (TK frame/window): Description
	    timer (int): Description
	    TIMING (TYPE): Description
	"""

	def __init__(self,root,TIMING,HARD = True):
		self.root = root
		self.mathEntry = 0    
		self.answer = 0
		self.TIMING = TIMING
		self.timer  =0 
		self.correct = 0 
		self.HARD = HARD
		self.gui()  

	def mathFocus(self,event):
			self.mathEntry.focus()

	def gui(self):
		 """Called from __init__ to create the MathApp GUI
		 """
		 #Create Containers 
		 top_frame = Frame(self.root, bg='grey' ,height=40, pady=3)
		 center = Frame(self.root, bg='gray', height=40, padx=3, pady=3)
		 btm_frame = Frame(self.root, bg='white', height=40, pady=3)
		 #Configure the weight of the root
		 self.root.rowconfigure(0, weight = 3)
		 self.root.rowconfigure(1, weight = 23)
		 self.root.rowconfigure(2, weight = 1)
		 self.root.columnconfigure(0,weight = 1)
		 #Attach the containers to the root
		 top_frame.grid(row=0, sticky="news")
		 center.grid(row=1, sticky="news")
		 btm_frame.grid(row=2, sticky="news")
		 #Configure the weight of the frames
		 top_frame.rowconfigure(0, weight = 1)
		 top_frame.columnconfigure(0, weight = 1)
		 center.columnconfigure(0,weight = 1)
		 btm_frame.columnconfigure(0,weight = 1)
		 btm_frame.rowconfigure(0, weight = 1)

		 #Question Creation	
		 r1 = random.randrange(1,9)
		 r2 = random.randrange(1,9)
		 if self.HARD:

		 	r3 = random.randrange(3,7) #Difficulty Modifier
		 	r4 = random.randrange(3,5)  #Difficulty Modifier
		 	r1 = r1*r3 
		 	r2 = r2*r4
		 op = random.randrange(1,4)
		 if (op==1):
				self.answer = r1 + r2
				eqn = "%d + %d" %(r1,r2)
		 elif (op==2):
		 		if(r1 > 12):	#Cap at maxed of 12 for difficulty
		 			r1 = random.randrange(6,12)
		 		if(r2>12):
		 			r2 = random.randrange(6,12)
				self.answer = r1*r2
				eqn = "%d * %d" %(r1,r2)
		 elif( op ==3):
				if (r1>r2):
					self.answer = r1-r2
					eqn = "%d -  %d" %(r1,r2)
				else:
					self.answer = r2-r1
					eqn = "%d -  %d" %(r2,r1)
		 else:
				self.answer = r2
				eqn = "%d  /  %d" %(r1*r2,r1)

		 instruction = "Please answer the question above and press Enter"
		 instruction_T = Label(center,fg = 'black',bg = "grey", font = 5,text = instruction)		
		 #Insert Equation to GUI
		 text1 = Text(top_frame, font = 20, height=1, width=10) #equation
		 text1.insert(END,eqn)
		 text1.tag_configure("center", justify='center')
		 text1.config(state=DISABLED)
		 text1.grid(row = 0, column = 0, columnspan = 2,rowspan = 2)
		 #Insert Entry to GUI
		 L1 = Label(center, text="Your answer: ", bg = 'grey', font = 40)
		 
		 self.mathEntry = Entry(center, bd =5, font =40)
		 #Attaching widget
		 timeL = Label(btm_frame, text="Time Left:00 ",bg = 'white',font = 40)
		 self.timer = Timer(timeL,self.TIMING,[timeL,btm_frame]) 
		 timeL.grid(row =0, column = 0) 
		 
		 instruction_T.grid(row = 0,column =0, columnspan = 2)
		 L1.grid(row = 1, column = 0)
		 self.mathEntry.grid(row = 1, column = 1)
		 self.mathEntry.bind("<Return>",self.OnEnter)
		 self.root.bind_all("<F2>",self.mathFocus)
		 
	def OnEnter(self,event):
		 global answer
		 global score
		 global refreshApp
		 global app_Timer
		 widget = event.widget
		 value = widget.get()
		 if(len(value)>0):
				value = int(value)
				
				if (not(value == self.answer)):
					 widget.config(bg = "red")
					 self.correct = -1
					
				else:
					 widget.config(bg = "green")
					 self.correct = 1
					 
class memoryApp():
	def __init__(self,root,TIMING, HARD = True):
		self.answer = 0
		self.root = root
		self.TIMING = TIMING
		self.timer = 0
		self.HARD = HARD
		self.correct = 0
		if self.HARD:
			self.memory = [0,0,0,0,0,0,0,0,0]
			self.widgetC = [0,0,0,0,0,0,0,0,0,0,0]
		else:
			self.memory = [0,0,0,0]
			self.widgetC = [0,0,0,0,0,0]
		
		
		self.memoryApp()

	def OnEnterM(self,event):
		 widget = event.widget
		 value = widget.get()
		 if(len(value)>0):
				value = int(value)
				
				if (not(value ==self.answer)):
					widget.config(bg = "red")
					self.correct = -1
				
				else:
					widget.config(bg = "green")
					self.correct = 1
					 
	def showQ(self,event):
			
			for i in range(len(self.widgetC)-1):
					self.widgetC[i].config(fg="grey")
			self.widgetC[-2].config(fg = "black")
			self.widgetC[-1].focus()

	def memoryApp(self):
		#Containers Creation
		top_frame = Frame(self.root, bg='grey' ,height=40, pady=3)
		center = Frame(self.root, bg='gray', height=40, padx=3, pady=3)
		btm_frame = Frame(self.root, bg='white', height=40, pady=3)
		 #Windows Configuration
		self.root.rowconfigure(0, weight = 3)
		self.root.rowconfigure(1, weight = 20)
		self.root.rowconfigure(2, weight = 1)
		self.root.columnconfigure(0,weight = 1)
		 #Attaching Containers to window
		top_frame.grid(row=0, sticky="news")
		center.grid(row=1, sticky="news")
		btm_frame.grid(row=2, sticky="news")
		center.columnconfigure(0,weight = 1)
		btm_frame.columnconfigure(0,weight = 1)
		btm_frame.rowconfigure(0,weight =1)
		if (self.HARD):
		 #Containers Configuration
			top_frame.columnconfigure(0, weight = 1)
			top_frame.columnconfigure(1,weight = 1)
			top_frame.columnconfigure(2,weight = 1)
			top_frame.rowconfigure(0,weight = 1)
			top_frame.rowconfigure(1,weight = 1)
			top_frame.rowconfigure(2,weight = 1) 
			btm_frame.columnconfigure(0,weight = 1)
			btm_frame.rowconfigure(0,weight =  1)
			#Question Creation
			for i in range(9):
				self.memory[i]=(random.randrange(0,3))
			for r in range(3):
				for c in range(3):
					self.widgetC[c+r*3]=Label(top_frame,text = self.memory[c+r*3], borderwidth = 3, font = 20, bg = 'grey')
					self.widgetC[c+r*3].grid(row = r,column =c)
			
		else:
			#Easy Version
			top_frame.columnconfigure(0, weight = 1)
			top_frame.columnconfigure(1,weight = 1)
			top_frame.rowconfigure(0,weight = 1)
			top_frame.rowconfigure(1,weight = 1)
			for i in range(4):
				self.memory[i]=(random.randrange(0,3))
			for r in range(2):
				for c in range(2):
					self.widgetC[c+r*2]=Label(top_frame,text = self.memory[c+r*2], borderwidth = 3, font = 20, bg = 'grey')
					self.widgetC[c+r*2].grid(row = r,column =c)

		r2 = random.randrange(2) # Random number to choose 1 of the question
		if ((r2 == 0)):
			r1 = random.randrange(0,3)
			L1 = Label(center, text="How many %d there are: "%r1, fg = 'grey',bg = 'grey', font = 30)
			self.answer = self.memory.count(r1)			 
		else:
			r1 = random.randrange(1,5)
			L1 = Label(center, text="What number is at position %d "%r1, fg = 'grey',bg = 'grey', font = 30)
			self.answer = self.memory[r1-1]
		#Widget Creation			
		
		self.widgetC[-2] = L1
		self.root.bind_all("<F3>",self.showQ)
		instruction = "Press F3 to reveal the question and answer it"
		instruction_T = Label(center,fg = 'black',bg = "grey", font = 5,text = instruction)						 
		instruction_T.grid(row =0 , column =0, columnspan = 2)
		L1.grid(row = 1, column = 0)
		E2 = Entry(center, bd =5, font = 30)
		self.widgetC[-1] = E2 
		E2.grid(row = 1 ,column = 1)
		E2.bind("<Return>",self.OnEnterM)
		timeL = Label(btm_frame, text="Time Left:00 ",bg = 'white',font = 40)
		self.timer = Timer(timeL, self.TIMING,[timeL,btm_frame])
		timeL.grid(row =0, column = 0)

class session(object):

	def __init__(self,SEQUENCE = [4,0,2,6,3,0,1,6,3,0,2,6,3,0,5,6],controller = True,window = None,NUMBERING = True,TestingModel = False,DETAILS = True):
			self.DETAILS = DETAILS
			self.testingModel = TestingModel
			self.stopExportFlag = False
			self.NUMBERING = NUMBERING
			self.reset()
			self.root1 = None
			self.correct_spath = "win-buzzer.wav"
			self.wrong_spath = "fail-buzzer.wav"
			self.experimentFolder = ""	
			if (window == None):
				self.window = Tk()
				self.window.attributes('-fullscreen', True)

				self.window.focus_force()
				self.window.focus_set()

				if (TestingModel):
					self.window.title('TestingModel')
				else:
					self.window.title('Training Model')
				self.window.geometry('{}x{}'.format(460, 350))
				try:
					self.window.wm_iconbitmap('favicon.ico')
				except:
					print("unable to create icon")
					pass
			else:
				self.window = window
			self.SEQUENCE = SEQUENCE
			self.nextSeq = 0
			self.username = ""
			self.HARD = False
			if TestingModel:
				self.controller = emotivControl.emotivControl_RealTime()
			else:
				if controller:
					self.controller = emotivControl.emotivControl()
				else:
					self.controller = None
			
			self.stressLevelP = -1
			self.stressLevelA = -1
			self.information = -1
			if (len(self.SEQUENCE) > 0):
				self.decodeSequence()

	def reset(self):
		self.STARTING_TIME = 60
		self.STARTING_TIME_QUESTION = 10
		self.currentTime = 0
		self.answer = [0,0,0,0]
		self.score = 0
		self.penalty = 10
		self.points = 10
		self.elpsed_time = 0
		self.app_Timer = [0,0,0]
		self.refreshApp = []
		self.root = 0
		self.ctr_left,self.ctr_right, self.ctr_mid, self.top_frame,self.center,self.btm_frame = 0,0,0,0,0,0
		self.answer = [0,0,0,0]
		self.TIMEUP = False
		self.questions = [0,0,0] 
		self.time_label = 0
		self.score_label = 0 
		self.ansLog = []
		self.curPts = [self.points,self.points,self.points]
	
	def decodeSequence(self):
		"""Summary
		#Sequence decoder: 0)startScreen 1)Long setup(easy) 2)Short setup(hard) 3) relaxSession 4)inputPageUserName  6)inputPageStressLevel
		Returns:
			Boolean: True if there the seqeuence is complete, False otherwise
		"""
		SEQUENCEINFO = {1: "LowStress" , 2: "HighStress", 3: "RelaxSession", 4: "Username", 6: "StressLevel",99: "DEBUG"}
		default_font = tkFont.nametofont("TkDefaultFont")
		default_font.configure(family="Helvetica")
		print self.experimentFolder
		self.window.option_add("*Font", default_font)
		if (self.nextSeq >= len(self.SEQUENCE)):
			print ("Completed Session")
			self.window.destroy()
			return True
		x = self.SEQUENCE[self.nextSeq]	
		self.nextSeq = self.nextSeq + 1
		self.root = Frame(self.window)
		self.root.pack(fill=BOTH, expand=1)
		if (x == 0):					#StartScreen
			self.startScreen()
		elif (x == 1):					#Long; Easy
			if not(self.controller ==None):
				self.information = SEQUENCEINFO[x]
				self.controller.information = SEQUENCEINFO[x]
				self.controller.startExport()
				self.stopExportFlag = True
			self.STARTING_TIME_QUESTION = 20
			self.HARD = False
			self.stressLevelA = 1 
			self.setup()
			if not(self.controller == None):
				self.controller.stopAndConvert()
			# self.endingScreen()
		elif (x == 2):					#Hard; Short
			if not(self.controller ==None):
				self.information = SEQUENCEINFO[x]
				self.controller.information = SEQUENCEINFO[x]
				self.controller.startExport()
				self.stopExportFlag = True
			self.HARD = True
			self.STARTING_TIME_QUESTION = 15
			self.stressLevelA = 2
			self.setup()
			if not(self.controller == None):
				self.controller.stopAndConvert()
				# self.endingScreen()
		elif(x == 3): 				#Relax
			if not(self.controller ==None):
				self.information = SEQUENCEINFO[x]
				self.controller.information = SEQUENCEINFO[x]
				self.controller.startExport()
				self.stopExportFlag = True
				self.stressLevelA = 0
				self.stressLevelP = 0
				outputFile = self.experimentFolder + self.username + ".txt"
				if (self.NUMBERING):
					fileName = self.username + "-" + str(self.controller.curN) +".csv"		
				else:
			 		fileName = self.username + str(self.information) + ".csv"
				print ("outputFile = %s"%outputFile)
				util.StressLeveltoText(outputFile, fileName, self.stressLevelA, self.stressLevelP)
			self.relaxSession()
		elif(x == 4):				#Input Username
			self.inputPage(type_input = "Username")	
			if not(self.controller == None):
				self.controller.username = self.username
			self.experimentFolder = cwd + "//" + self.username + "//"
			self.endSeq()
		elif(x==5):
			if not(self.controller ==None):			#Level3?
				self.information = SEQUENCEINFO[x]
				self.controller.information = SEQUENCEINFO[x]
				self.controller.startExport()
				self.stopExportFlag = True
			self.HARD = False	
			self.STARTING_TIME_QUESTION = 10
			self.stressLevelA = 3
			self.setup()	
			if not(self.controller == None):
				self.controller.stopAndConvert()
		
		elif(x==6):
			self.inputPage(type_input ="StressLevel") #to obtain stressLevelP
			if not(self.controller == None):
				outputFile = self.experimentFolder + self.username + ".txt"
				if (self.NUMBERING):
					fileName = self.username + "-" + str(self.controller.curN - 1 ) +".csv"	
				else:
				 	fileName = self.username + str(self.information) + ".csv"
				print ("outputFile = %s"%outputFile)
				util.StressLeveltoText(outputFile, fileName, self.stressLevelA, self.stressLevelP)
			self.endSeq()
		
		elif(x==99):
			if not(self.controller ==None):
				self.controller.startExport()
				self.stopExportFlag = True
				self.controller.username = "99"
				self.controller.dir = cwd + "\\" + "99"	
			self.HARD = False
			self.STARTING_TIME_QUESTION = 5
			self.stressLevelA = 1
			self.STARTING_TIME = 10
			self.setup()
			if not(self.controller == None):
				self.information = SEQUENCEINFO[x]
				self.controller.information = SEQUENCEINFO[x]
				self.controller.stopAndConvert()
		else:
			print("Invalid sequence detected: %s"%str(x))
		return False

	def playsound(self, correct = True):
		try:
			if (correct):
				winsound.Beep(1000,400)
				#winsound.PlaySound(self.correct_spath, winsound.SND_FILENAME)
			else:
				winsound.Beep(2000,400)
				#winsound.PlaySound(self.wrong_spath, winsound.SND_FILENAME)
		except:
			return -1 

	def setup(self):
			# create all of the main containers
			self.top_frame = Frame(self.root, bg='#9999FF', width=450, height=20, pady=3)
			self.center = Frame(self.root, bg='gray', width=450, height=40, padx=3, pady=3)
			#root Configuration
			self.root.grid_rowconfigure(0, weight=1)
			self.root.grid_rowconfigure(1, weight=10)
			self.root.grid_columnconfigure(0, weight=1)
			self.top_frame.rowconfigure(0,weight = 1)
			self.top_frame.columnconfigure(0,weight = 1)
			self.top_frame.columnconfigure(1,weight = 1)
			self.center.grid_rowconfigure(0, weight=1)
			self.center.grid_columnconfigure(0, weight=1)
			self.center.grid_columnconfigure(1, weight=1)
			self.center.grid_columnconfigure(2, weight=1)

			self.top_frame.grid(row=0, sticky="news")
			self.center.grid(row=1, sticky="news")
			if (self.testingModel):
				#Add btm frame for the predicted Stress level widget
				self.btm_frame = Frame(self.root, bg='white', width=450, height=45, pady=3)
				self.root.grid_rowconfigure(2, weight=1)
				self.btm_frame.grid(row=2, sticky="nsew")
				predictedSL_L = Label(self.btm_frame, text="PredictedSL", font = 40,bg = 'gray')
				predictedSL_E = Entry(self.btm_frame, bd =5, font = 20, bg = 'gray')
				predictedSLProb_E = Entry(self.btm_frame,bd = 5, font =20, bg = 'gray')
				predictedSL_L.grid(row =0, column = 0)
				predictedSL_E.grid(row =0, column = 1)
				predictedSLProb_E.grid(row = 0, column = 2)
				self.predictedSL_Widget = [predictedSL_L,predictedSL_E,predictedSLProb_E]
			#layout all of the main containers
			# create the widgets for the top frame
			self.time_label = Label(self.top_frame, text='Time Left: 00', bg = '#9999FF' ,font = 90)
			self.score_label = Label(self.top_frame, text='Current Score: 00' ,bg = '#9999FF',font = 90)
			# layout the widgets in the top frame
			self.time_label.grid(row=0, column=0)
			self.score_label.grid(row=0, column=1)
			# create the center widgets
			#1st column = ColourApp
			self.ctr_left = Frame(self.center, bg='blue', width=250, height=250)
			self.questions[0] = colourApp(self.ctr_left,self.STARTING_TIME_QUESTION,HARD = self.HARD)
			#2nd Column = MathApp
			self.ctr_mid = Frame(self.center, bg='yellow', width=250, height=250)
			self.questions[1] = mathApp(self.ctr_mid,self.STARTING_TIME_QUESTION, HARD = self.HARD)
			#3rd Column = MemoryApp
			self.ctr_right = Frame(self.center, bg='green', width=250, height=250)
			self.questions[2] = memoryApp(self.ctr_right,self.STARTING_TIME_QUESTION, HARD = self.HARD)
			#Place all Apps
			self.ctr_left.grid(row=0, column=0, sticky="nesw")
			self.ctr_mid.grid(row=0, column=1, sticky="nesw")
			self.ctr_right.grid(row=0, column=2, sticky="nesw")
			self.updateAfterTime()
			self.root.mainloop()

	def endSeq(self):
		if not(self.root1 == None):
			self.root1.destroy()
			self.root1 = None 
		if (self.stopExportFlag):
			# self.information = self.stressLevelA
			self.controller.information = self.stressLevelA
			self.controller.stopAndConvert()
		self.stopExportFlag = False
		
			# self.endingScreen()
		self.root.destroy()
		self.reset()
		self.decodeSequence()

	def relaxSession(self):
		try:
			self.root1 = Toplevel()
			self.root1.attributes('-fullscreen', True)
			directory = os.getcwd()
			directory = os.path.join(directory,'assets')
			imageFile = os.path.join(directory, 'relaxingPicture', str(random.randrange(1,5)) + ".jpg")
			imageFile1 = directory +"\\assets\\relaxingPicture\\" + str(random.randrange(1,5)) + ".jpg"
			# print (imageFile,imageFile1)
			self.original = Image.open(imageFile)
			width,height = self.original.size
			self.ratio = float(float(height)/float(width))
			self.display = Canvas(self.root1, bd=0, highlightthickness=0)
			self.image = ImageTk.PhotoImage(image = self.original, master= self.display)
			self.display.pack(fill=BOTH, expand=1)
			self.display.create_image(0, 0, image=self.image, anchor=NW, tags="IMG")
			self.root1.bind("<Configure>", self.resize)
			self.endAfterTime(50)
			self.root1.mainloop()
	
		except Exception as e: 
			print("error in relaxSession...")
			print(e)
			self.endAfterTime(50)

	def resize(self, event):
		try:
		#size = (event.width, int(self.ratio*event.width))
			size = (event.width,event.height)
			
			resized = self.original.resize(size,Image.ANTIALIAS)
			self.image = ImageTk.PhotoImage(resized)
			self.display.delete("IMG")
			self.display.create_image(0, 0, image=self.image, anchor=NW, tags="IMG")
		except:
			print("error in resize...")
			print(e)
			self.endAfterTime(5)

	def inputPage(self,type_input = "Username",image = None):
		"""Input Page of username and stress Level
		
		Args:
			type_input (str, optional): Default: Username, Accept: "Username", "StressLevel"
		"""
		#Configure background
		
		self.root.columnconfigure(0,weight = 1)
		self.root.columnconfigure(1,weight = 1)

		self.root.config(background = "grey")
		entry = Entry(self.root, bd =5, font = 40)
		entry.focus()
		if (type_input == "Username"):
			self.root.rowconfigure(0,weight = 1)
			label = Label(self.root, bg = "grey", text = "User name:", font = 40)
			self.root.rowconfigure(1,weight = 5)
			frame = Frame(self.root)
			self.insertPicture(frame, os.getcwd()+"\\assets\\instruction.jpg")
			frame.grid(row = 1, column = 0, columnspan = 2,padx = 5, pady = 5)

		else:
			self.root.rowconfigure(0,weight = 1)
			label = Label(self.root, bg = "grey", text = "Stress Level:\n 1) No stress\n 2) Normal\n 3) Slightly Stressful\n 4) Really Stressful", font = 40)
		label.grid( row =0,column = 0, sticky = "ew")
		entry.grid(row =0  ,column = 1, sticky = "ew")
		if (type_input == "Username"):
			entry.bind("<Return>", self.enterUserName)
		else:
			entry.bind("<Return>",self.enterStressLevel)
		self.root.mainloop()

	def insertPicture(self, frame, pictureLocation):
		print(pictureLocation)
		# self.display = Canvas(frame, bd=0, highlightthickness=0)
		self.img = ImageTk.PhotoImage(master = self.window, image = Image.open(pictureLocation)) 
		# self.display.create_image(0, 0, image=self.img, anchor=NW, tags="IMG")
		# self.display.pack(fill=BOTH, expand=1)
		self.panel = Label(frame, image = self.img)
		self.panel.pack(side = "bottom", fill = "both", expand = "yes")


	def enterStressLevel(self,event):
		self.stressLevelP = int(event.widget.get())
		self.root.quit()

		# self.endSeq()	

	def enterUserName(self, event):
		self.username = event.widget.get()
		targetLocation = cwd +"\\"+ self.username
		if not os.path.exists(targetLocation):
			 os.makedirs(targetLocation)	
		if not(self.controller == None):
			self.controller.username = self.username 
			self.controller.dir = cwd + "\\" + self.username
		self.root.quit()
		# self.endSeq() 
		

	def	startScreen(self):
		self.countdown = Label(self.root, text='Time Left: 00' ,font = 45)
		self.countdownT = Timer(self.countdown,10)
		self.countdown.pack(fill = BOTH, expand = 1)
		self.updateTimer()
		self.root.mainloop()

	def endingScreen(self):
		score_label = Label(self.root, text = 'Your Final Score: %d'%self.score, font = 80)
		self.score = 0
		score_label.pack(fill = BOTH, expand = 1)
		self.endAfterTime(5)			
		self.root.mainloop()

	def endAfterTime(self,time):
			self.root.after(time*1000,self.endSeq)

	def updateTimer(self):
		self.countdown.after(100,self.updateTimer)
		if (self.countdownT.TIMEUP):
			self.endSeq() 
		else:
			self.countdownT.updateTimer()	

	def refreshQuestion(self,index):
		if (index == 0):
			self.questions[0] = colourApp(self.ctr_left,self.STARTING_TIME_QUESTION,self.HARD)
		elif(index == 1):
			self.questions[1] = mathApp(self.ctr_mid,self.STARTING_TIME_QUESTION,self.HARD)
		else:
			self.questions[2] = memoryApp(self.ctr_right,self.STARTING_TIME_QUESTION, self.HARD)

	def updateAfterTime(self,refreshRate = 100):
			#decrease main timer
			self.time_label.after(refreshRate,self.updateAfterTime)
			self.questions[0].colourCheckState()
			self.elpsed_time = self.elpsed_time + 1
			self.currentTime = self.STARTING_TIME - self.elpsed_time*refreshRate/1000
			if self.STARTING_TIME == -1:
				return
			if (self.currentTime == -1):
					self.STARTING_TIME = -1
					self.TIMEUP = True
					if(self.DETAILS):
						util.insertlog("FinalScore:%d"%self.score,folderpath = self.experimentFolder)
					print("Time up: Your final score is : %d"%self.score)
					tkMessageBox.showinfo("Information",'Your Final Score: %d, Press Okay to continue'%self.score,parent = self.root)
					self.endSeq()

			if (self.testingModel): #assuming testingModel is the model itself
				if(self.elpsed_time%10 ==0):
					
					currentValues = pd.DataFrame(self.controller.getDict())
					currentValues_pp = preprocessing(currentValues,typepp = "signal")
					predictedCurrentSL = self.testingModel.predict(currentValues_pp.master_dataset)
					predictedCurrentSLProb = self.testingModel.predict_proba(currentValues_pp.master_dataset)[0]
					E1,E2 = self.predictedSL_Widget[1],self.predictedSL_Widget[2]
					# print (E1,E2,predictedCurrentSL,predictedCurrentSLProb)
					E1.config(state = NORMAL)
					E1.delete(0, END)
					E1.insert(0, str(predictedCurrentSL[0]))
					E1.config(state = DISABLED)
					E2.config(state = NORMAL)
					E2.delete(0, END)
					E2.insert(0, str(predictedCurrentSLProb[predictedCurrentSL[0]]))
					E2.config(state = DISABLED)
			
			try:		
				self.time_label.config(text = 'Time Left: %d'%self.currentTime)
			except Exception as e: 
				print ("unable to updateTimer")
				print (e)
				return -1
			for i in range(3):
				self.questions[i].timer.updateTimer()
				if ((self.questions[i].correct == 1) or (self.questions[i].correct == -1)): #to decrease the score if the person do not do the 3 question
					if self.DETAILS:
						util.insertlog(folderpath = self.experimentFolder,stringToBeInput = "%i,%i,%i"%(self.currentTime,i,self.questions[i].correct))
					self.ansLog.append(i)
					if (self.ansLog.count(i) > 2):
						self.points = self.points - 5
						if (self.points <0):
							self.points = 0
				if ((0 in self.ansLog) and (1 in self.ansLog) and (2 in self.ansLog)):
					self.points = 10
					self.ansLog = []
				if (self.questions[i].correct == 1):
					self.score = self.score + self.points
					self.playsound()
					self.refreshQuestion(i)
				if ((self.questions[i].correct == -1) or (self.questions[i].timer.TIMEUP)):
					self.score = self.score - self.penalty
					self.playsound(False)
					self.refreshQuestion(i)
			self.score_label.config(text = 'Current Score: %d'%self.score)

if __name__ == "__main__":
	#Sequence decoder: 0)startScreen 1) setup(short) 2) setup(long) 3) relaxSession 4)inputPageUserName 5)setup(superHard) 6)inputPageStressLevel
	SEQUENCE_FINAL2 = [4,0,1,6,3,0,2,6,3,0,1,6,3,0,2,6]
	SEQUENCE_FINAL = [4,0,2,6,3,0,1,6,3,0,2,6,3,0,5,6]
	SEQUENCE = [2]
	#session1 = session(SEQUENCE = SEQUENCE,TestingModel = True)
	#session1 = session(SEQUENCE = SEQUENCE_FINAL)    
	#settings1 = settingsGUI()
	#settings1.run()
	#session(SEQUENCE = [3])
