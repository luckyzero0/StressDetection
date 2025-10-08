from session import *
from analysisGUI import *

import threading

class testingModel():
	def __init__(self,SEQ = [2],settings= {"models" : ["LDA"]}):
		self.SEQ =  SEQ
		self.username = ""
		self.folder = ""
		self.root = Tk()
		self.root.attributes('-fullscreen', True)
		self.settings = settings
		temp = analysisGUI(EMOTIV_ON = False,settings = settings,windowSize = 128, modelsInsert = 0, window = None,controller = False)
		self.model = temp.currentModel
		self.gui()
		
	def gui(self):
		print self.model
		self.session = session(SEQUENCE = self.SEQ,TestingModel = self.model)

class testingModelv1():
	def __init__(self,SEQ = [2],settings= {"models" : ["NB"]}):
		self.SEQ =  SEQ
		self.root = Tk()
		self.root.attributes('-fullscreen', True)
		self.settings = settings
	
		self.gui()

	def gui(self):
		# create all of the main containers
		self.top_frame = Frame(self.root, bg='#9999FF', width=450, height=50, pady=3)
		self.center = Frame(self.root, bg='gray', width=450, height=40, padx=3, pady=3)
		#self.btm_frame = Frame(self.root, bg='white', width=450, height=45, pady=3)
		#layout all of the main containers
		self.root.grid_rowconfigure(1, weight=1)
		self.root.grid_columnconfigure(0, weight=1)
		self.top_frame.grid(row=0, sticky="nsew")
		self.center.grid(row=1, sticky="news")
		
		self.analysisgui = analysisGUI(EMOTIV_ON = False,settings = self.settings,windowSize = 128, modelsInsert = 0)
		# threading.Thread(target = self.sessionStart).start()
		threading.Thread(target = self.analysisStart).start()
		self.sessionStart()
		# self.root.mainloop()

	def sessionStart(self):
		session(SEQUENCE = self.SEQ, window = self.top_frame, controller = None)
			#self.btm_frame.grid(row=3, sticky="nsew")
			# create the widgets for the top frame
	def analysisStart(self):
		self.analysisgui.dashboard_init(window = self.center)
		return 0

if __name__ == '__main__':
	testingModel()