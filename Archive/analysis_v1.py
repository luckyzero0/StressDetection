import utilities as util
import time as t
from sklearn import model_selection
import pickle
import os
import glob
import pandas as pd
import numpy as np
from scipy.signal import butter,lfilter,cheby2,convolve, hann
import matplotlib.pyplot as plt
from scipy.signal import freqz
from sklearn.preprocessing import MinMaxScaler
import sklearn.preprocessing as sklearnpp
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC
from StringIO import StringIO
from sklearn.decomposition import PCA
SAMPLEFREQUENCY = 128
#http://scipy.github.io/old-wiki/pages/Cookbook/ButterworthBandpass
def butter_bandpass(lowcut, highcut, fs, order):
   
	nyq = 0.5 * fs
	low = lowcut / nyq
	high = highcut / nyq
	b, a = butter(order, [low, high], btype='band') #numerator denominator ('ba')
	return b, a

def cheby2_bandpass(lowcut,highcut, fs, order):
	rs = 20 # minimum attenuation required in the stop band.
	nyq = 0.5 * fs
	low = lowcut/ nyq
	high = highcut/ nyq
	b,a = cheby2(order,rs,[low,high], btype = 'band')  
	return b,a 

def bandpass_filter(data, lowcut, highcut, fs, order=5, type = "cheby2"):
	b,a = 0,0
	if (type == "cheby2"):
		b, a = cheby2_bandpass(lowcut, highcut, fs, order=order)
	elif (type == "butter"):

		b, a = butter_bandpass(lowcut, highcut, fs, order=order)
	y = lfilter(b, a, data)
	return y

def hanning(dataset, windowSize):
	window = hanning(windowSize)
	output = convolve(dataset,window)
	return 	output

	# freqs, psd = scipy.signal.welch(dataset, fs=128, window='hamming')


def importCSV(csvFileName):
	dataset = 0 
	print csvFileName 
	dataset = pd.read_csv(csvFileName,index_col=0)
	# print dataset.describe()
	return dataset	

class Signal():
	def __init__(self,name = "", raw_data = 0, theta_band = 0, alpha_band = 0, beta_band = 0):
		self.name = name
		self.raw_data = raw_data
		self.theta_band = theta_band
		self.alpha_band = alpha_band
		self.beta_band = beta_band

	def sumSignal(self, signal):
		if (isinstance(self.theta_band, (int,float))):
			self.theta_band = signal.theta_band
			self.beta_band = signal.beta_band
			self.alpha_band = signal.alpha_band
			return 0 
		
		for x in zip(self.theta_band,signal.theta_band):
			self.theta_band = sum(x)
		for x in zip(self.alpha_band,signal.alpha_band):
			self.alpha_band = sum(x)
		for x in zip(self.beta_band,signal.beta_band):
			self.beta_band = sum(x)

class sessionData(object):

	def __init__(self,username =0, signals = [], dependentVariable = 0):
		self.username = username
		self.signals = signals
		self.dependentVariable = dependentVariable

class preprocessing(object):
	def __init__(self, csvFileName, typepp = "file",stressList = -1,featureCreation = True):		
		self.csvFileName = csvFileName		
		self.LISTOFREMOVE = ['Quality', 'X Value', 'Y Value', 'Z Value', 'Timestamp', 'COUNTER'	,'INTERPOLATED'	,'RAW_CQ' , 'GYROX'	,'GYROY','TIMESTAMP','ES_TIMESTAMP','FUNC_ID','FUNC_VALUE','MARKER'	,'SYNC_SIGNAL', 'Unnamed']
		self.BANDS = [[4,8],[8,13],[14,26]]
		self.SAMPLEFREQUENCY = 128
		self.windowSize = 128
		self.currentFile = ""
		self.scaler = ""
		self.signals = []
		self.typepp = typepp
		self.master_dataset = pd.DataFrame()  #for each session
		self.master_datasetU = 0 #for each user
		self.master_datasetS = pd.DataFrame() #for all the subject
		self.features = pd.DataFrame()
		self.flag = True
		self.exceptionalFiles = ["Training", "Resting"]
		if (not(stressList == -1)):
			if (stressList.isinstance("str")):
				print stressList
				stressList = phaseStressLevel(stressList, filename= True)

		elif((stressList == -1) & (not(typepp == "file"))):
			os.chdir(csvFileName)
			result = [i for i in glob.glob('*.{}'.format('txt'))]
			print result[0]
			stressList = phaseStressLevel(result[0], filename= True)
			print stressList
		
		
		if not((typepp == "file")):
			os.chdir(csvFileName)
			result = [i for i in glob.glob('*.{}'.format('csv'))]
			frame = []
			index = 0 
			for x in result:
				if (self.checkFile(x)):
					continue
				self.currentFile = [x,index]
				self.dataset = importCSV(x)
				for y in self.LISTOFREMOVE:
					self.removeColumns(y) #remove all the unnessary columns
				self.transformation() #BPF into Beta, Theta, Delta 

				#feature Creation
				self.featureCreation(INSERT_MASTER = False)
				if not(stressList == -1):
					
					self.assignStressLevel(ActualStresslevel=0,PerceivedStressLevel=0,insertList = stressList)
				#insert dataset into frame and reset variables	
				print self.master_dataset.describe()
				temp = self.master_dataset 
				frame.append(temp)
				self.master_dataset = pd.DataFrame()
				self.dataset = 0
				index = index + 1
				print "-----"
			print ("frame: %d"%len(frame))
			self.master_datasetU=pd.concat(frame)

		else:
			self.currentFile = x
			self.dataset = importCSV(self.csvFileName)
			for x in self.LISTOFREMOVE:
				self.removeColumns(x)
			self.transformation()
			if not(stressList == -1):
					self.assignStressLevel(stressList)
		if (featureCreation):
			self.featureCreation()
	
	def checkFile(self,x):
		for z in self.exceptionalFiles:
			if(z in x):
				return True
		return False
	def transformation(self):
		# if (self.typepp == "file"):
		# 	dataset = self.master_dataset
		# else:
		# 	dataset = self.master_datasetU

		# print list(self.dataset)
		
		print list(self.master_dataset)
		for x in range(len(list(self.dataset))):
			if (self.scaler == "min_max"):
				self.scaler = MinMaxScaler()
				normalise = self.scaler.fit_transform(self.dataset.iloc[: ,x])
			elif(self.scaler == "none"):
				normalise = self.dataset.iloc[:,x]
			else:
				normalise = sklearnpp.scale(self.dataset.iloc[:,x])
			
			signal = Signal(name = ((list(self.dataset))[x]))
			for i in range(len(self.BANDS)):
				lowcut = self.BANDS[i][0]
				highcut = self.BANDS[i][1]
				fs  = SAMPLEFREQUENCY
				y = bandpass_filter(normalise, lowcut, highcut, fs , order = 8)
				filtered = convolve(y, hann(self.windowSize))

				if (i == 0):
					signal.theta_band = filtered
					name_m = signal.name + " theta_band"
					try:
						self.master_dataset.insert(0,column = name_m ,value =  filtered)
					except:
						self.master_dataset.fillna(value = filtered, axis = name_m)	

				elif (i ==1):
					signal.alpha_band = filtered
					name_m = signal.name + " alpha_band"
					try:
						self.master_dataset.insert(0,column = name_m, value = filtered)
					except:
						self.master_dataset.fillna(value = filtered, axis = name_m)	
				elif (i==2):
					signal.beta_band = filtered
					name_m = signal.name + " beta_band"
					try:
						self.master_dataset.insert(0,column = name_m, value = filtered)
					except:
						self.master_dataset.fillna(value = filtered, axis = name_m)	
			self.signals.append(signal)

	def assignStressLevel(self,ActualStresslevel=0,PerceivedStressLevel=0,insertList = 0):
		
		
		if (not(insertList == 0)):
			if (isinstance(insertList[0][0],str)):
				for x in insertList:
					if(x[0] == self.currentFile[0]):
						ActualStresslevel = insertList[0][1]
						PerceivedStressLevel = insertList[0][2]
						break
			else:
				ActualStresslevel = insertList[self.currentFile[1]][1]
				PerceivedStressLevel = insertList[self.currentFile[1]][2]
		

		if not("stressLevel" in list(self.master_dataset.values)):
				self.master_dataset.insert(0,column = "Actual SL", value = ActualStresslevel)
				self.master_dataset.insert(0,column = "Perceived SL", value = PerceivedStressLevel)
		else:
			self.master_dataset.fillna(value = ActualStresslevel, axis = "Actual SL")
			self.master_dataset.fillna(value = PerceivedStressLevel, axis = "Perceived SL")

	def exportMasterToCSV(self,path = ""):
		self.master_dataset.to_csv(path)

	def removeColumns(self, removeName = "Quality"):
		columnList = list(self.dataset)
		temp = []
		for x  in columnList:
			if(removeName in x):
				temp.append(x)
		self.dataset.drop(temp,axis = 1, inplace = True)		
		return 0 

	def featureCreation(self,INSERT_MASTER = True):
		
		# f1 = electrodes_pair, f2 = electrodes_group, f3 = electrodes_area
		electrodes_pair = [["AF3","AF4"],["F7","F8"], ["F3","F4"], ["T7","T8"], ["P7","P8"], ["O1","O2"]]
		electrodes_group = [["Frontal",["AF","F"]], ["Temporal", ["T"]], ["Parietal", ["P"]],["Occipital",["O"]]]
		electrodes_area = [["Left", [3,7,1]],["Right",[4,2,8]]]
		#assymetric between each pairs
		feature1 = []
		for x in electrodes_pair:
			name = x[0] + "-" + x[1]
			signal = Signal(name = name)

			temp1 = 0
			temp2 = 0
			outputa = []
			outputb  = []
			outputt = []
			for y in self.signals:
				if(y.name.find(x[0])>=0):
					temp1 = y
				elif(y.name.find(x[1])>=0):
					temp2 = y
			for a in range(len(temp1.beta_band)):
				outputb.append(abs(temp1.beta_band[a] - temp2.beta_band[a]))
				outputa.append(abs(temp1.alpha_band[a] - temp2.alpha_band[a]))
				outputt.append(abs(temp1.theta_band[a] - temp2.theta_band[a]))
			if (INSERT_MASTER):
				name_m = name + " alpha_band"
				self.master_dataset.insert(0,column = name_m, value = outputa)
				name_m = name + " beta_band"
				self.master_dataset.insert(0,column = name_m, value = outputb)
				name_m = name + " theta_band"
				self.master_dataset.insert(0,column = name_m, value = outputt)
			signal.alpha_band = outputa
			signal.beta_band = outputb
			signal.theta_band = outputt
			feature1.append(signal)
		#electrodes_group	
		feature2 = []
		for x in electrodes_group:
			name = x[0] + " electrodes_group"
			signal = Signal(name = name)
			for y in self.signals:
				for a in x[1]:
					if(y.name.find(a)>=0):
						# if (signal.beta_band ==0):
						# 	signal = y
						# else:
						# 	signal.beta_band = sum(x) for x in 
						# print signal.beta_band, y.beta_band
						# signal.beta_band = signal.beta_band + y.beta_band
						# signal.alpha_band = signal.alpha_band + y.alpha_band
						# signal.theta_band = signal.theta_band + y.theta_band
						signal.sumSignal(y)
			if (INSERT_MASTER):
				name_m = name + " alpha_band"
				self.master_dataset.insert(0,column = name_m, value = signal.alpha_band)
				name_m = name + " beta_band"
				self.master_dataset.insert(0,column = name_m, value = signal.beta_band)
				name_m = name + " theta_band"
				self.master_dataset.insert(0,column = name_m, value = signal.theta_band)
			feature2.append(signal)
		#electrodes_area
		feature3 = []
		for x in electrodes_area:
			name = x[0] + "electrodes_area"
			signal = Signal(name = name)
			for y in self.signals:
				for a in x[1]:
					if(y.name.find(str(a))>=0):
						# signal.beta_band = signal.beta_band + y.beta_band
						# signal.alpha_band = signal.alpha_band + y.alpha_band
						# signal.theta_band = signal.theta_band + y.theta_band
						signal.sumSignal(y)
			if (INSERT_MASTER):
				name_m = name + " alpha_band"
				self.master_dataset.insert(0,column = name_m, value = signal.alpha_band)
				name_m = name + " beta_band"
				self.master_dataset.insert(0,column = name_m, value = signal.beta_band)
				name_m = name + " theta_band"
				self.master_dataset.insert(0,column = name_m, value = signal.theta_band)
				feature3.append(signal)
		return feature1,feature2,feature3
	

	#information
def showDiagram(x):
	scaler = MinMaxScaler()
	x = scaler.fit_transform(x)
	orderDiagram = False
	fs = 128
	lowcut = 4
	highcut = 8
	figureNumber = 1
	if (orderDiagram):
		plt.figure(figureNumber)
		plt.clf()
		for order in[3,6,8]:
			b,a = butter_bandpass(lowcut,highcut,fs,order  = order)
			w,h = freqz(b,a, worN = 2000)
			plt.plot((fs*0.5/np.pi)*w, abs(h),label = "order = %d"%order)
		plt.xlabel('Frequency(Hz)')
		plt.ylabel('Gain')
		plt.grid(True)
		plt.legend(loc = 'best')	
		figureNumber =  figureNumber + 1
	filterType = True
	if (filterType):
		T = len(x) / 128
		nsamples = len(x)
		t = np.linspace(0, T, nsamples, endpoint=False)
		plt.figure(figureNumber)
		plt.clf()
		plt.plot(t, x, label='PreProcessing signal')
		y = bandpass_filter(x, lowcut, highcut, fs, order = 8)
		plt.plot(t, y, label='Filtered signal cheby2')
		y = bandpass_filter(x, lowcut, highcut, fs, order = 8, type = "butter")
		plt.plot(t, y, label='Filtered signal butter')
		plt.xlabel('time (seconds)')
		plt.grid(True)
		plt.axis('tight')

		figureNumber = figureNumber + 1
		plt.legend(loc='upper left')
		plt.figure(figureNumber)
		plt.clf()
		fig, (ax_orig, ax_filt) = plt.subplots(2,1, sharex = True)
		ax_orig.plot(y)
		ax_orig.set_title('Original pulse')
	
		filtered = convolve(y, hann(128))
	
		ax_filt.plot(filtered)
		ax_filt.set_title('Filtered signal')
		fig.show()
		plt.show()


def visualise(x, time = 0, label = 1,single =True):
	if (time == 0):
		if (single):
			T = len(x) / 128
			nsamples = len(x)
		else:
			T = len(x[0])/128
			nsamples = len(x[0])
	else :
		T = time 
	
	t = np.linspace(0, T, nsamples, endpoint=False)
	plt.figure(1)
	plt.clf()
	i = 0
	if (single):
		plt.plot(t, x, label=i)
	else:
		for a in range(len(x)): 

			if (label == 1):
				plt.plot(t, x[a], label=i)

			else:
				plt.plot(t, x[a] ,label = label[i])
			i = i + 1
	plt.legend(loc='upper left')			
	plt.xlabel('time (seconds)')
	plt.axis('tight')
	plt.grid(True)
	plt.show()	

class model_creation(object):
	def __init__(self, dataset, classifiers = ["LR","LDA","CART","NB"],y = 'Actual SL',y2 = 'Perceived SL'):
		self.dataset = dataset
		self.models = []
		self.CVTRIGGER = True
		self.Y = self.dataset.loc[:,y]
		self.Y2 = self.dataset.loc[:,y2]
		self.X = self.dataset
		self.X = self.X.drop(labels = [y,y2],axis = 1 )
		time = 0
		self.seed = 123
		
		self.results = []
		
		for x in classifiers:
			if (x == "LR"):
				self.models.append(('LR', LogisticRegression()))
			elif (x == "LDA"):
				self.models.append(('LDA', LinearDiscriminantAnalysis(solver = 'lsqr', shrinkage = 'auto')))
			elif (x == "KNN"):			
				self.models.append(('KNN', KNeighborsClassifier()))
			elif (x == "CART"):
				self.models.append(('CART', DecisionTreeClassifier()))
			elif (x == "NB"):
				self.models.append(('NB', GaussianNB()))
			elif (x == "SVM"):
				self.models.append(('SVM', SVC()))
		self.retrain(self.CVTRIGGER)

	def crossValidation(self,model,name = ""):
		scoring = 'accuracy'
		kfold = model_selection.KFold(n_splits=10, random_state=self.seed)
		cv_results = model_selection.cross_val_score(model,self.X, self.Y, cv=kfold, scoring=scoring)
		self.results.append(cv_results)
		msg = "%s: mean: %f std: (%f)" % (name, cv_results.mean(), cv_results.std())
		print(msg)
		return cv_results

	def retrain(self,CVTRIGGER= True):
		for x in self.models:
			time = t.time()
			print "fitting: " + x[0]
			x[1].fit(self.X,self.Y)
			if (CVTRIGGER):
				self.crossValidation(x[1],x[0])
			print "Time Took: %d"%(t.time()-time)

	def PCA(self,FIGURE = True, n = 0):
		if (FIGURE):
			pca = PCA(n_components=10)
			pca.fit(self.X)
			var= pca.explained_variance_ratio_
			var1=np.cumsum(np.round(pca.explained_variance_ratio_, decimals=4)*100)
			plt.plot(var1)
			plt.ylabel("Cumulative Proportion of Variance Explained")
			plt.xlabel("Principal Component")
			plt.show()
		if not(n==0):
			pca = PCA(n_components = n)
			return pca.fit_transform(self.X)

					
	def transform(dataset, classifier = "default"):
		classifier = self.models[0]
		for x in models:
			if (x[0] == classifier):
				classifier = self.models[0]
				break
		return classifier.transform()

def pickleObject(Object, outputPath):
	if not("pkl" in outputPath):
		outputPath = outputPath + ".pkl"
	output = open(outputPath, 'wb')
	pickle.dump(Object, output)
	output.close()
	return 


def unpickle(outputPath):
	if not("pkl" in outputPath):
		outputPath = outputPath + ".pkl"
	print outputPath
	outputFile = open(outputPath, 'rb')
	output = pickle.load(outputFile)
	outputFile.close()
	return output

def StressLeveltoText(outputFile,fileName,stressLevel,perceivedSL):
		f = open(outputFile,'ab')
		for x in range(len(fileName)):
			f.write("%s - Actual Stress:%d     Perceived Stress:%d\n"%(fileName[x],stressLevel[x], perceivedSL[x]))
		f.close()
		return 0	
			
def phaseStressLevel(outputFile, filename = True):
	f = open(outputFile,'r')
	text = f.readlines()
	output = []
	index = -1
	for x in text: 
		index = index +1
		temp1 = 0
		temp2 = 0
		temp3 = ""
		
		#phase the lines: Everyline is the session 
		for y in range(len(x)): 
			if((x[y] == "-")&(filename)):
				temp3 = x[0:(y-1)]
			else:
				temp3 = index
		
			if (x[y] == ":"):
				try:
					if (temp1==0):
						temp1 = int(x[y+1])
					else:
						temp2= int(x[y+1])
						break
				except:
					if (temp1==0):
						temp1 = int(x[y+2])
					else:
						temp2= int(x[y+2])
						break
						
		output.append([temp3,temp1,temp2])			
	f.close()
	return output
# Filter a noisy signal.

def analysisGUI(self):
      filename = askopenfilename()
      pp = None
      models = None
      #to identify pickle type
      if (filename[-2:] == ".pkl" ):
         temp = analysis.unpickle(filename)
         try:
            temp1 = temp.windowSize     
            pp = temp
         except:
            models = temp
      else:

if __name__ == "__main__":
	path = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\Harshit\\'
	# path1 = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\Abhishek\\Abhishek _26_EEG Data (Testing 1).csv'
	# pp = preprocessing(path1)
	pp = preprocessing(path,typepp = "folder")	
	util.pickleObject(pp, "28-1-18_pp")
	#pp = unpickle(path + "28-1-18_pp.pkl")
	# print list(pp.master_datasetU)


	# models = model_creation(pp.master_datasetU,classifiers = ["NB"])
	# inti_x = models.X
	# for x in range(3,10):
	# 	print ("Current n values = %d"%x)
	# 	models.X = inti_x
	# 	models.X = models.PCA(FIGURE = False, n = x)
	# 	models.retrain()


	# pickleObject(models, "Harshit_model_23-1-18_SVM")

	# f1,f2,f3  = pp.featureCreation()
	# pickleObject([pp,f1,f2,f3],"18-1-18")
	# pp, f1, f2, f3 = unpickle("18-1-18")
	# print pp.master_dataset.describe()

	# filename = ["monkey.csv","Donkey.csv"]
	# stressLevel = [1,2]
	# perceivedSL = [4,5]
	# StressLeveltoText("test.txt",filename,stressLevel,perceivedSL)
	# print phaseStressLevel("C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\Harshit\\Harshit_20_Testing Results.txt",False)

#	visualise([f2[0].beta_band,f2[1].beta_band,f2[2].beta_band,f2[3].beta_band],single = False, label = [f2[0].name,f2[1].name,f2[2].name,f2[3].name])

	#f1p.from_array(f1[0].beta_band)
	#showDiagram(f1[0].beta_band)

