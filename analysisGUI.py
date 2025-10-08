from analysis import *
from utilities import *
			


class analysisGUI():
	def __init__(self,EMOTIV_ON = False,settings = {"models" : ["LDA"]},windowSize = 128, modelsInsert = 0, window = None,controller = True):

		self.predictedCurrentSL = 0 
		self.predictedCurrentSLProb = 0.0
		EMOTIV_ON = EMOTIV_ON
		models = None
		settings = settings
		self.selected = None
		
		if (modelsInsert == 0) :
			self.currentModel = self.getModel(classifiers = settings["models"])
		else:
			self.currentModel = modelsInsert.models[0][1]

		if (controller):
				self.controller = emotivControl_RealTime(SIZE = windowSize)	
				
				
		if (EMOTIV_ON):
			self.dashboard_init(window,classifiers = settings["models"])
		
	def getModel(self,classifiers = None):
		pp = None
		temp1 = 0
		currentModel = -1
		filename = askopenfilename()
		#to identify pickle type
		if (filename[-4:] == ".pkl" ):
			#pickled file selected
			temp = unpickle(filename)
			try:
			#pickled file consist of the preprocessing class
				temp1 = temp.windowSize     
				pp = temp
				models = model_creation(pp.master_datasetU, classifiers)		  
			except:
			#pickled file consist of the model class
				print ("models dectected")
				models = temp
		else:
			#pickled file is csv = preprocessing and modeling required
			filename=filename[:filename.rfind("/")]
			pp = preprocessing(filename,typepp = "folder")
			outputPath = filename +"_pp"+ ".pickle"
			pickleObject(pp, outputPath)
			models = model_creation(pp.master_datasetU,classifiers)
			outputPath = filename +"_mc"+ ".pickle"
			pickleObject(models, outputPath)

		if (len(models.models) > 1):
			listElements = []
			for x in models.models:
				listElements.append(x[0])
			self.window = Tkinter.Tk()
			self.window.title("Testing Model")
			self.listbox(self.window, listElements)
			for x in models.models:
				if (x[0] == self.selected):
					selectedModel = x[1]
					self.currentModel = selectedModel
					break
		else:
			selectedModel = models.models[0][1]
		try:
			self.window.destroy()
		except:
			pass
		self.currentModel = selectedModel
		return self.currentModel
			


	def getCurrentInput(time):
		SENSORS = ['F3','FC5','F7','T7','P7','O1','O2','P8','T8','F8','AF4','FC6','F4']
		last_sensors = sensors.sensors_mapping.copy()
		output = []
		for x in SENSORS:
		#last_sensors = next_task.packet_data.sensors
			last_sensors[x]['value']


	def dashboard_init(self,AUTO_REFRESH_DURATION = 1000,currentTimePeriod = -1,MAXY = 5,MINY = 0, MAXX = 10, MINX = 0 ,btmFigure = [],window = None,horizontal = True, plotSL = False):
		self.btmFigure = btmFigure
		self.canvas2 = None
		self.btmFigure = btmFigure
		self.plotSL = plotSL
		x = 0
		y = 0
		self.lineArray = []
		#Creating Window
		if (window == None):
			self.window = Tkinter.Tk()
			self.window.title("Testing Model")
		else:
			self.window = window
		background = ['#4169E1','#000080','#191970']
		top_frame = Tkinter.Frame(self.window, bg=background[0], height=45, pady=3)
		center = Tkinter.Frame(self.window, bg=background[1], height=40, padx=3, pady=3)
		self.btm_frame = Tkinter.Frame(self.window, bg=background[2],  height=40, pady=3)
		
		#Attaching Frames
		if horizontal:
			top_frame.grid(row = 0, column = 0)
			center.grid(row = 0, column = 1)
			self.btm_frame.grid(row = 0 ,column = 2)	
		else:
			top_frame.grid(row = 0, column = 0)
			center.grid(row = 1, column = 0)
			self.btm_frame.grid(row = 2 ,column = 0)

		#Creating middle Predicted Stress Level Figure
		self.AUTO_REFRESH_DURATION = AUTO_REFRESH_DURATION
		self.currentTimePeriod = currentTimePeriod
		if (plotSL):
			figure = Figure(figsize=(5,5), dpi=100)
			self.ax=figure.add_subplot(111) #If the three integers are I, J, and K, the subplot is the Ith plot on a grid with J rows and K columns. Return Axis
			self.ax.set_title("Predicted Stress Level")
			self.ax.set_xlim(MINX,MAXX)
			self.ax.set_ylim(MINY,MAXY)
			self.line, =self.ax.plot(x,y,'ko-')
			self.canvas = FigureCanvasTkAgg(figure, master = center)
			self.canvas.show()
			self.canvas.get_tk_widget().pack(side=Tkinter.BOTTOM, fill=Tkinter.BOTH, expand=True)
		#Creatubg btm Predicted Stress Level Figure
		if not(btmFigure == []):
			figure2= Figure(figsize = (1,2), dpi = 100)
			self.canvasBtm = []
			for x,index in zip(btmFigure, range(len(btmFigure))):
				ss=figure2.add_subplot(110+index+1) #If the three integers are I, J, and K, the subplot is the Ith plot on a grid with J rows and K columns. Return Axis
				ss.set_title(x)
				ss.set_xlim(MINX,MAXX)
				ss.set_ylim(MINY,MAXY)
				line, = self.ax.plot(x,y)
				self.lineArray.append(line)
			self.canvas2 = FigureCanvasTkAgg(figure2, master = self.btm_frame)
			self.canvas2.show()
			self.canvas2.get_tk_widget().pack(side=Tkinter.BOTTOM, fill=Tkinter.BOTH, expand=True)
		#currentTime and currentLevel in top_frame
		self.E1 = self.entry(window = top_frame, label = "predictedCurrentSL", method = "set", value = self.predictedCurrentSL, background = background[0], mainloop = False, grid = 0)
		self.E2 = self.entry(top_frame, "predictedProbability", method = "set", value = self.predictedCurrentSLProb, background = background[0], mainloop = False, grid = 1)
		#graph using center_frame

		
		# btm frame???
		self.refresh()
		self.window.mainloop()
		

	def refresh(self):
		self.btm_frame.after(1000, self.refresh)
		self.predictedCurrentSL = 0 
		self.lengthOfBuffer =  10
		currentValues = pd.DataFrame(self.controller.getDict())
		
		#currentValues.from_dict(self.controller.getDict(), )
		currentValues_pp = preprocessing(currentValues,typepp = "signal")
		#print(currentValues_pp.master_dataset.describe())
		# print len(list(currentValues_pp.master_dataset))

		self.predictedCurrentSL = self.currentModel.predict(currentValues_pp.master_dataset)
		# print len(self.predictedCurrentSL)
		self.predictedCurrentSLProb = self.currentModel.predict_proba(currentValues_pp.master_dataset)[128]
		# print len(self.currentModel.predict_proba(currentValues_pp.master_dataset))
		# print (zip(self.currentModel.classes_, self.predictedCurrentSLProb))
		self.E1.config(state = Tkinter.NORMAL)
		self.E1.delete(0, Tkinter.END)
		self.E1.insert(0, str(self.predictedCurrentSL[0]))
		self.E1.config(state = Tkinter.DISABLED)

		self.E2.config(state = Tkinter.NORMAL)
		self.E2.delete(0, Tkinter.END)
		self.E2.insert(0, str(self.predictedCurrentSLProb[self.predictedCurrentSL[0]]))
		self.E2.config(state = Tkinter.DISABLED)
		if self.plotSL:
			self.graph_refresh()	

	def graph_refresh(self):
		self.LENGTH_OF_GRAPH = 5
		if(self.currentTimePeriod > self.LENGTH_OF_GRAPH):
			self.ax.set_xlim(self.currentTimePeriod-self.LENGTH_OF_GRAPH,self.currentTimePeriod+self.LENGTH_OF_GRAPH)
		self.currentTimePeriod = self.currentTimePeriod + 1
		x = np.concatenate((self.line.get_xdata(),[self.currentTimePeriod]))
		y = np.concatenate((self.line.get_ydata(),[self.predictedCurrentSL[0]]))
		self.line.set_data(x,y)
		self.canvas.show()
		if not(self.btmFigure == []):
			if(self.currentTimePeriod > self.LENGTH_OF_GRAPH):
				self.ax.set_xlim(self.currentTimePeriod-self.LENGTH_OF_GRAPH,self.currentTimePeriod+self.LENGTH_OF_GRAPH)
			x = np.concatenate((self.line.get_xdata(),[self.currentTimePeriod]))
			y = np.concatenate((self.line.get_ydata(),[self.predictedCurrentSL[0]]))
			self.line.set_data(x,y)
			self.canvas.show()
		# plt.pause(self.AUTO_REFRESH_DURATION/1000)

	def doubleclick_listbox(self, event):
		widget = event.widget
		selection = widget.curselection()
		value = widget.get(selection[0])
		#print ("selection:", selection, ": '%s'" %value)
		self.selected = value
		self.window.quit()
		self.window.destroy()
		return 0

	def listbox(self,window, listElements,mainloop = True,background = "grey"):
		lb  = Tkinter.Listbox(window, height = len(listElements) + 1, font = 20 , selectmode = 'SINGLE' , bg = background)
		for x in range(len(listElements)): 
			lb.insert(x,listElements[x])
		lb.bind("<Double-Button-1>", self.doubleclick_listbox)
		lb.pack(fill=Tkinter.BOTH)
		if mainloop:
			window.mainloop()

	def entry(self,window, label,method ="get",value = 0,mainloop = True, background = "Blue",grid = -1):

		label = Tkinter.Label(window, text=label, font = 40,bg = background)
		entryWidget = Tkinter.Entry(window, bd =5, font = 40, bg = background)
		
		if not(grid == -1):
			label.grid(row = grid, column = 0)
			entryWidget.grid(row = grid, column = 1)
		else:	
			label.pack(side = Tkinter.LEFT)
			entryWidget.pack(side = Tkinter.RIGHT)
		if (method == "get" ):
			entryWidget.bind("<Return>",self.OnEnter)
		else:
			entryWidget.insert(0, str(value))
			entryWidget.config(state = Tkinter.DISABLED)
		if (mainloop):
			window.mainloop()
		else:
			return entryWidget

	def OnEnter(self,event):
		widget = event.widget
		value = widget.get
		self.selected= value


