
from Tkinter import *
import random
import session as ss
from analysis import *
from tkinter.filedialog import askopenfilename
from emotivControl import emotivControl
from settingsGUI import settingsGUI
import utilities as util
import os

button_abg = '#ADD8E6'
button_bg = 'blue'
util.checkIfSRC()

class gui(object):

   """GUI for the main main
   
   Attributes:
       settings (dict): Dictionary of the Settings
       top (Tk.Window): Top Level of the Window
   """

   def __init__(self):
      self.top = Tkinter.Tk()
      self.settingsGUI = settingsGUI()
      self.top.focus_force()
      self.top.focus_set()
   
   def mainApp(self):
      """Main Application 
      """
      B1 = Tkinter.Button(self.top, text ="Training Model", command = self.trainingModel, pady = 5, relief = "raised" , bd = 5, bg = button_bg, activebackground = button_abg)
      B2 = Tkinter.Button(self.top, text ="Testing Model", command = self.testingModel, pady = 5, relief = "raised" , bd = 5, bg = button_bg, activebackground = button_abg)
      B3 = Tkinter.Button(self.top, text ="Setting", command = self.settingsFunction, pady = 5, relief = "raised" , bd = 5, bg = button_bg, activebackground = button_abg)
      B4 = Tkinter.Button(self.top, text ="Analysis", command = self.analysis, pady = 5, relief = "raised" , bd = 5, bg = button_bg, activebackground = button_abg)
      B5 = Tkinter.Button(self.top,text = "Demo", command = self.demo, pady = 5, relief = "raised" , bd = 5, bg = button_bg, activebackground = button_abg)
      B1.pack()
      B2.pack()
      B3.pack()
      B4.pack()   
      B5.pack()
      self.top.mainloop()

   def demo(self):
      self.settings = self.settingsGUI.loadSetting()
      util.insertlog("--Demo")
      session = ss.session(SEQUENCE = self.settings["Demo"]["SequenceOrder"],controller = self.settings["Demo"]["Controller"])
      return 0 

   def settingsFunction(self):
      self.settings = self.settingsGUI.loadSetting()
      self.settingsGUI.run()
      self.settings = self.settingsGUI.settings


   def trainingModel(self):
      self.settings = self.settingsGUI.loadSetting()  
      session = ss.session(SEQUENCE = self.settings["Experiment"]["SequenceOrder"],controller = self.settings["Experiment"]["Controller"])
   

   def analysis(self):
      self.settings = self.settingsGUI.loadSetting()
      from analysisGUI import analysisGUI
      agg = analysisGUI(EMOTIV_ON = True)
      return 0 

   def testingModel(self):
      self.settings = self.settingsGUI.loadSetting()
      from TestingModel import testingModel
      tm  = testingModel(settings = self.settings["TestingModel"])      

if __name__ == "__main__":
   gui = gui()
   gui.mainApp()
