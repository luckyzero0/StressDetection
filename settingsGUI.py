from Tkinter import *

import utilities
utilities.checkIfSRC()
class settingsGUI(object):

	"""Create the setting page of the main meun
	
	Attributes:
	    bg (str): background colour
	    header (list): list of categories
	    settings (dict): list of dictionary 
	    strVarDict (dict): Description
	    typeDict (dict): Description
	"""

	def __init__(self):
		self.bg = 'white'
		self.header = []
		self.typeDict = {}
		self.strVarDict = {}
		self.settings = {}		

	def saveSetting(self,output,outputFile = "setting.txt"):
		f= open(outputFile,'w')
		writeline = ""
		for cat in output.keys():
			f.write("--%s\n"%(cat))

			for label in output[cat].keys():
				curType = self.typeDict[label]
				writeline = "%s(%s):"%(label,curType)
				f.write(writeline)
				if (curType == 'a'):
					temp = "["
					for x in output[cat][label]:
						if (str(x).isalpha()):
							temp = temp + "'" + str(x) +"'" +","
						else:
							temp = temp + str(x) + ","
					temp = temp.rstrip(",") +"]"
					f.write(temp)
				elif (curType == 'i'):
					f.write(str(output[cat][label]))
				else:
					f.write(output[cat][label])
				f.write('\n')
		f.close()

	def loadSetting(self,outputFile = "setting.txt"):
		
		f = open(outputFile,'r')
		output = {} #{Category:{Label: Value,....},...}
		text = f.readlines()
		curCat  = "" 
		curLabel = ""
		curValue = ""
		typeLabel = ""
		for y in text: 
			y = y.rstrip('\n')  #remove trailing new line
			if((y[:2] == "--")): #Category Line
				curCat = y[2:]
				output[curCat] = {} 
			else:				#Label Line
				curLabel = y[:y.find("(")]
				typeLabel = y[y.find("(")+1:y.find(")")]
				self.typeDict[curLabel] = typeLabel
				y = y[y.find(")")+1:]
				if (typeLabel == 'a'):
					temp  = y[y.find(":")+1:]
					temp = temp.lstrip("[")
					temp  = temp.rstrip("]")
					temp = temp.split(',')
					for a in range(len(temp)):
						if (('"' in temp[a]) | ("'" in temp[a])):
							temp[a] = temp[a].replace("'","")
							temp[a] = temp[a].replace('"',"")
						else:
							temp[a] = int(temp[a])

					output[curCat][curLabel] = temp
				elif (typeLabel == 'i'):
					output[curCat][curLabel] = int(y[y.find(":")+1:])
				elif(typeLabel == 'f'):
					output[curCat][curLabel] = float(y[y.find(":")+1:])
				elif(typeLabel == 's'):
					output[curCat][curLabel] = y[y.find(":")+1:]
		return output

	def save(self):
		temp = []
		for x in self.settings.keys():
			for y in self.settings[x].keys():
				if (self.typeDict[y] == 's'):
					self.settings[x][y] = self.strVarDict[y].get()
				elif (self.typeDict[y] == 'i'):
					try:
						self.settings[x][y] = int(self.strVarDict[y].get())
					except Exception as e: 
						print ("strVarDict: ")
						print (self.strVarDict[y])
						print (e)
				elif (self.typeDict[y] == 'a'):
					temp = self.strVarDict[y].get()
					temp = temp.rstrip("]")
					temp = temp.lstrip("[")
					temp = temp.split(',')
					for a in range(len(temp)):
						temp[a] = temp[a].replace("'","")
						temp[a] = temp[a].replace('"',"")
						if (temp[a].isdigit()):
							print (temp[a])
							temp[a] = int(temp[a])

					self.settings[x][y] = temp
		self.saveSetting(output = self.settings)
		print (self.settings)
		# self.root.destroy()

	def run(self,root=None):

		if (root == None):
			root = Tk()
			root.config(bg = "white")
		self.settings = self.loadSetting()
		root.focus_force()
		root.columnconfigure(0, weight = 1)
		root.columnconfigure(1, weight = 1)
		curRow = 0
		 #{Category:{Label: Value,....},...}
		for x in self.settings.keys():
			cat = Label (root, text = x, fg = 'black', bg = self.bg, font = "Helvetica 13 bold italic underline")
			cat.grid(row = curRow, column = 0 , columnspan = 2)
			curRow = curRow +1
			for y in self.settings[x].keys():
				label = Label(root,text = y, fg = 'black', bg = self.bg, font = 11)
				self.strVarDict[y] = StringVar()
				entry = Entry(root,font = 11, textvariable = self.strVarDict[y], fg = 'black')
				entry.insert(0,self.settings[x][y])
				label.grid(row = curRow, column = 0)
				entry.grid(row = curRow, column = 1)
				curRow = curRow +1
		saveButton = Button(root, text= "Save", command = self.save, font = 11)
		saveButton.grid(row = curRow,column = 1)		
		root.mainloop()

if __name__ == '__main__':
	setting = settingsGUI()
	setting.run()