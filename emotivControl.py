"""
Controller for Emotiv HeadGear
"""

import time
from emokit.emotiv import Emotiv
import threading
import os
import utilities
utilities.checkIfSRC()
class Queue():

	    """Class Object: Queue for dequeue and enqueue
	    
	    Attributes:
	        items (list): Array to be used as the Queue 
	    """

	    def __init__(self,size):
	    	self.items = []
	    	self.resetQueue(size)
	    
	    def resetQueue(self,size):
			for x in range(size):
				self.items.append(0)	
	    
	    def insertAndPop(self,item):
	    	self.enqueue(item)
	    	self.dequeue()

	    def enqueue(self, item):
	        self.items.insert(0,item)
	
	    def dequeue(self):
	        return self.items.pop()
	    def getItems(self):
	    	return self.items
	   
class emotivControl_RealTime():

	"""Controller for EmotiveControl for real time
	
	Attributes:
	    directory (str): Working Director
	    output_path (str): output path in relative to the working director
	    sensorDict (dict): Buffer
	    SENSORS (list): Array of Sensors Name
	    SIZEOFPACKET (int): PacketSize for the device
	"""
	
	def __init__(self,SIZE=10,THREAD  = True,directory = ".", output_path = ""):

		self.SENSORS = ['F3','FC5','F7','T7','P7','O1','O2','P8','T8','F8','AF4','FC6','F4','AF3']
		self.SIZEOFPACKET = SIZE
		currentPacket = 0
		self.sensorDict = {}
		self.directory = directory
		self.output_path = output_path
		self.initSensorDictionary()
		if THREAD:
			threading.Thread(target = self.start).start()

	#Abstract method
	def startExport(self):
		return 0
	def stopAndConvert(self):
		return 0

	def start(self,timeToSleep = 1,maximumArray = 20):
		"""Main method to start exporting data from the device
		
		Args:
		    timeToSleep (int,1, optional): time to sleep 
		    maximumArray (int,20, optional): maximum size of buffer
		"""
		flag = True
		if not(self.output_path == ""):
			emotiv = Emotiv(display_output = False, verbose = True, write = True, output_path = self.output_path)
		else:
			emotiv = Emotiv(display_output=False, verbose=True, write = False)

		with emotiv as headset:
			while True:
				packet = headset.dequeue()
				if packet is not None:
					try:
						currentPacket = packet.sensors.copy()		
						self.getCurrentInput(currentPacket)
					except:
						pass
				time.sleep(timeToSleep)

	def initSensorDictionary(self):
		for x in self.SENSORS:
			self.sensorDict[x] = Queue(self.SIZEOFPACKET)

	def getDict(self):
		temp = {}
		for x in self.SENSORS:
			a = self.sensorDict[x].getItems()
			temp[x] = a
		return temp


	def getCurrentInput(self,packet, Print = False):
		for x in self.SENSORS:
			if Print:
				print("%s: %d"%(x,packet[x]['value']))
			self.sensorDict[x].insertAndPop(packet[x]['value'])
		return packet
		 	
	def stopExport(self):
		try:
			self.headset.stop()
		except Exception:
			print ("Unable to stop exporting from headset")
			pass	

class controllerv1():
	"""Summary: REMOVED
	Class to Control Threads
	Thread 1: Emotiv Control
	Thread 2(Main): GUI
	"""
	
	def __init__(self): 
		emotiv = emotivControl()
	def startReading(self):
		"""
		Start Running emotiv Threads
		"""
		threading.Thread(target = self.emotiv.startExport).start()

	def stopReading(self):
		"""
		Stop running emotiv thread and convert the output pathname to the desired output name. 
		"""

		emotiv.stopExport()
		try:
			threading.Thread(target = self.emotiv.startExport).stop()
		except: 
			print("startExport Thread failed to stop")
			pass

class emotivControl():
	#output_path = 'emotiv_values_%s.csv' % str(datetime.now()).replace(':', '-')
	def __init__(self, directory = ".", username = "Default", information = "", THREAD = True,TIME = -1,display = False, NUMBERING = True):

		self.headset = None
		self.dir = directory
		self.username = username
		self.information = information
		self.THREAD  = THREAD
		self.TIME = TIME
		self.DISPLAY = display
		self.NUMBERING = True
		self.curN = 0

	def convertEmotiv(self,name):
		if (len(os.listdir(self.dir))==0):
			print ("no emotiv_value found in %s to convert to %s"%(self.dir,name))
		for file in os.listdir(self.dir):
			if (file.find("emotiv_values")>=0):
				print (file,name)
				try:
					os.rename(self.dir + "\\" + file, self.dir + "\\" + name)
				except Exception as e:
					os.rename(self.dir + "\\"+file, self.dir+"\\" + "Copy Of -" + name)
					print (e)
					name = "Copy Of -" + name
				return name

	def _startExport(self):
		output_path = self.dir
		self.headset = Emotiv(display_output=self.DISPLAY, verbose=True, write=True, output_path = output_path )
		if not(self.TIME == -1):	
			time.sleep(self.TIME)
			self.headset.stop()			
	
	def startExport(self):	
		if self.THREAD:
			threading.Thread(target = self._startExport).start()
		else:
			self._startExport()	


	def stopExport(self):
		try:
			self.headset.stop()
		except Exception:
			print ("Unable to stop exporting from headset")
			pass

	def stopAndConvert(self,n=0):
		""" Stop exporting and rename the 
		
		Args:
		    n (int, optional): to toStopExporting
		Returns:
		    output_name: fileName of output
		"""
		try:
			if (n==0):
				self.stopExport()
			# output_name = self.dir + "\\" + (self.username + str(self.information) + ".csv")
			if (self.NUMBERING):
				temp = []
				for file in os.listdir(self.dir):
					if ((file.find(".csv")>=0) & (file.find(self.username)>=0)):
						temp.append(file)
				self.curN = len(temp)	
				output_name = (self.username+"-"+str(self.curN) +".csv")
			else:
				output_name = (self.username + "-" + str(self.information) + ".csv")
			output_name = self.convertEmotiv(output_name)
			
		except Exception as e: 
			print ("error: stopAndConvert, path: %s"%(output_name))
			print (e)
		return output_name

def demo(thread = True, display = False,RealTime = False):
	if (RealTime):
		ec = emotivControl_RealTime()
		
		while(True):
			time.sleep(1)
	else:
		ec= emotivControl(THREAD = thread,display = display)
		ec.username = "Testing 2"
		ec.information = "gg.com"
		ec.dir =os.getcwd() + "\\ExperimentalData"
		ec.startExport()
		for x in range(5):
			print x
			time.sleep(1)
		ec.stopAndConvert()

if __name__ == "__main__":
	demo(RealTime = True)





#Emotiv#
# def __init__(self, display_output=False, serial_number=None, is_research=False, write=False,
#                  write_encrypted=False, write_decrypted=False, write_values=True, input_source="emotiv",
#                  sys_platform=system_platform, verbose=False, output_path=None, chunk_writes=True, chunk_size=32):

"""
Sets up initial values.

:param display_output - Should non-error output be displayed to console?
:param serial_number - Specify serial_number, needed to decrypt packets for raw data reader and special cases.
:param is_research - Is EPOC headset research edition? Doesn't seem to work even if it is.
:param write - Write data to csv.
:param write_encrypted - Write encrypted data
:param write_values - Write decrypted sensor data, True overwrites exporting data from dongle pre-processing.
:param input_source - Source to read from, emotiv or a file name
           (must be a csv, exported from emokit or following our format)
:param sys_platform - Operating system, to avoid global statement
:param verbose - Detailed logging.
:param output_path - The path to output data files to.
:param chunk_writes - Write a chunk of data instead of a single line.
:param chunk_size - The number of packets to buffer before writing.

Expect performance to suffer when writing data to a csv, maybe.

"""