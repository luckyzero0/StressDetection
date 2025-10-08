from tkinter.filedialog import askopenfilename
import matplotlib.pyplot as plt
import itertools
from emotivControl import emotivControl_RealTime
import Tkinter
import time as t
import os
import glob
from emokit import sensors 
import utilities
from sklearn import model_selection

import pandas as pd
import numpy as np
from scipy.signal import butter,lfilter,cheby2,convolve, hanning, boxcar,fftconvolve
from sklearn import preprocessing as sk_pp
from sklearn.preprocessing import normalize, MinMaxScaler, RobustScaler, robust_scale, QuantileTransformer
from scipy.signal import freqz

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC, LinearSVC
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from StringIO import StringIO
from sklearn.decomposition import PCA, FastICA
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2TkAgg
from sklearn.metrics import confusion_matrix,classification_report,accuracy_score
utilities.checkIfSRC()
SAMPLEFREQUENCY = 128
# BANDS = [["alpha",8,13],["beta",14,26],["theta",4,8],["gamma",30,60],["delta",2,4]]
BANDS = [["alpha",8,13],["beta",14,26],["gamma",30,60]]
electrodes_pair = [["AF3","AF4"],["F7","F8"], ["F3","F4"], ["T7","T8"], ["P7","P8"], ["O1","O2"]]
electrodes_group = [["Frontal",["AF","F"]], ["Temporal", ["T"]], ["Parietal", ["P"]],["Occipital",["O"]]]
electrodes_area = [["Left", [3,7,1]],["Right",[4,2,8]]]
#http://scipy.github.io/old-wiki/pages/Cookbook/ButterworthBandpass
def butter_bandpass(lowcut, highcut, fs, order):
    """Create a butterworth bandpass filter
    
    Args:
        lowcut (double): Lowpass Frequency(hz)
        highcut (double): Highpass Frequency(hz)
        fs (double): Sampling Frequency(hz)
        order (int): Order of the filter
    
    Returns:
        b : numerator
        a : denominator
    """
    nyq = 0.5 * fs
    low = lowcut / float(nyq)
    high = highcut / float(nyq)
    b, a = butter(order, [low, high], btype='band') #numerator denominator ('ba')
    return b, a

def cheby2_bandpass(lowcut,highcut, fs, order):
    """Create a chebyshev2 bandpass filter
    
    Args:
        lowcut (double): Lowpass Frequency(hz)
        highcut (double): Highpass Frequency(hz)
        fs (double): Sampling Frequency(hz)
        order (int): Order of the filter
    
        Returns:
        b : numerator
        a : denominator
    """
    rs = 20 # minimum attenuation required in the stop band.
    nyq = 0.5 * fs
    low = lowcut/ nyq
    high = highcut/ nyq
    # b,a = cheby2(order,rs,[low,high], btype = 'band',analog = False)  
    b,a = cheby2(order,rs,[low,high], btype = 'bandpass',analog = False)  
    return b,a 

def importCSV(csvFileName):
    """importCSV from a fileName
    Args:
        csvFileName (TYPE): Description
    
    Returns:
        TYPE: Description
    """
    # print (csvFileName)
    dataset = pd.read_csv(csvFileName,index_col=0)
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
            if (self.theta_band==0):
                self.theta_band = signal.theta_band
                self.beta_band = signal.beta_band
                self.alpha_band = signal.alpha_band
                return 0
            else:
                self.theta_band = self.theta_band + signal.theta_band
                self.alpha_band = self.alpha_band  + signal.alpha_band
                self.beta_band = self.beta_band + signal.beta_band
        else:
            for x in range(len(self.theta_band)):
                self.theta_band[x] = self.theta_band[x] + signal.theta_band[x]
                self.alpha_band[x] = self.alpha_band[x]  + signal.alpha_band[x]
                self.beta_band[x] = self.beta_band[x] + signal.beta_band[x]

class preprocessing(object):
    def __init__(self, csvFileName, typepp = "file",stressList = -1,featureCreationFlag = True, windowSize = 128*5,overlap = 128,scaler = "min_max"):       
        self.csvFileName = csvFileName      
        self.LISTOFREMOVE = ['Quality', 'X Value', 'Y Value', 'Z Value', 'Timestamp', 'COUNTER' ,'INTERPOLATED' ,'RAW_CQ' , 'GYROX' ,'GYROY','TIMESTAMP','ES_TIMESTAMP','FUNC_ID','FUNC_VALUE','MARKER' ,'SYNC_SIGNAL', 'Unnamed']
        self.SAMPLEFREQUENCY = 128
        self.windowSize = windowSize
        self.overlap = overlap
        self.currentFile = ""
        self.scaler = scaler
        self.signals = []
        self.typepp = typepp
        self.master_dataset = pd.DataFrame()  #for each session
        self.master_datasetU = 0 #for each user
        self.master_datasetS = pd.DataFrame() #for all the subject
        self.features = pd.DataFrame()
        self.flag = True
        self.exceptionalFiles = ["Training", "Resting"] #Old Data consist of Training, Resting files
        self.FEATURECREATION = featureCreationFlag
        self.stressList = stressList
        self.run(typepp)
        
    def run(self,typepp):   
        #to find stresslist, txt
        print("Beginning preprocessing")
        if (not(self.stressList == -1)):
            if (self.stressList.isinstance("str")):
                self.stressList =utilities.phaseStressLevel(self.stressList, filename= True)

        elif((self.stressList == -1) & ((typepp == "folder"))):
            currentdir = os.getcwd()
            os.chdir(self.csvFileName)
            result = [i for i in glob.glob('*.{}'.format('txt'))]
            for i in result:
                if ("Details" in i):
                    result.remove(i)
            self.stressList = utilities.phaseStressLevel(result[0], filename= True)
            os.chdir(currentdir)
        else:
            #no Stress List
            pass


        if (typepp == "folder"):
            self.folderpp()
        elif(typepp == "file" ):
            self.filepp()
        else:
            #signal
            self.dataset = self.csvFileName
            self.transformation()
            self.featureCreation()
        print("Preprocessing Completed")

    def folderpp(self): 
            currentdir = os.getcwd()
            os.chdir(self.csvFileName)
            result = [i for i in glob.glob('*.{}'.format('csv'))]
            frame = []
            frame1 = []
            index = 0 
            for x in result:
                self.signals = []
                if (self.checkFile(x)):
                    continue
                self.currentFile = [x,index]
                self.dataset = importCSV(x)
                frame1.append(self.dataset)
                for y in self.LISTOFREMOVE:
                    self.removeColumns(y) #remove all the unnessary columns
                self.transformation() #BPF into Beta, Theta, Delta 
                #feature Creation                   
                if self.FEATURECREATION:
                    self.featureCreation(INSERT_MASTER = True)  
                #Insert Stress Level
                if not(self.stressList == -1):                  
                    self.assignStressLevel(ActualStresslevel=0,PerceivedStressLevel=0,insertList = self.stressList)
                #insert dataset into frame and reset variables                  
                temp = self.master_dataset 
                frame.append(temp)  
                self.master_dataset = pd.DataFrame()
                self.dataset = 0
                index = index + 1
            self.master_datasetU=pd.concat(frame)
            self.dataset = pd.concat(frame1)
            os.chdir(currentdir)



    def filepp(self):       
        #self.currentFile = x
        self.dataset = importCSV(self.csvFileName)
        for x in self.LISTOFREMOVE:
            self.removeColumns(x)
        self.transformation()
        #feature Creation
        if (self.featureCreation):
            print("Creating features")
            self.featureCreation()
            print(self.master_dataset.describe())
        if not(self.stressList == -1):
                self.assignStressLevel(self.stressList)
    
    def checkFile(self,x):
        for z in self.exceptionalFiles:
            if(z in x):
                return True
        return False
           
    def bandpass_filter(self, data, lowcut, highcut, fs, order=4, type = "cheby2"):
        """Create bandpass filter
        Currently have: chevby2 filter and butterworth filter
        
        Args:
            data (TYPE): Description
            lowcut (TYPE): Description
            highcut (TYPE): Description
            fs (TYPE): Description
            order (int, optional): Description
            type (str, optional): Description
        
        Returns:
            TYPE: Description
        """
        b,a = 0,0
        if (type == "cheby2"):
            b, a = cheby2_bandpass(lowcut, highcut, fs, order=order)
        elif (type == "butter"):
            b, a = butter_bandpass(lowcut, highcut, fs, order=order)
        y = lfilter(b, a, data)
        return y
    
    def slidingWindow(self,inputArray, windowSize, overlap):
        """Sliding Window with Hanning Window based on windowSize
            Functionality: Increase according to overlap. Escape if not the window is filled
        
        Args:
            inputArray (array): Input signal
            windowSize (int): window Size
            overlap (int): overlap in window 
        
        Returns:
            filtered(array): 
        """
        step = windowSize 
        curX = 0
        filtered = []
        temp  = []
        try:
            for x in inputArray:
                temp.append(x[0])
            inputArray = temp
        except:
            pass
        for startNumber in range(0,len(inputArray),windowSize - overlap):
            if (startNumber+windowSize >len(inputArray)):
                break
            if(startNumber<0):
                startNumber = 0
            window = hanning(windowSize)
            temp = fftconvolve(inputArray[startNumber:startNumber+windowSize], window,mode = "same")
            temp1 = temp[0] 
            filtered.append(temp1)
        return filtered

    
    def baselineFilter(self,signal):
        """Remove DC-Offset
        
        Args:
            signal (pd.Series): raw signal
        
        Returns:
            pd.Series: signal with DC offset
        """
        return signal - signal.mean()       
    
    def removeOutliers(self,signal):
        """Remove outliers(defined as mean + 3std)
        Args:
            signal(pd.series): raw signal
        
        Returns:
            (pd.Series) : signal with outliers replaced with the 3std
        """

        mean = abs(signal.mean())
        outliers = 3*signal.std() + mean
        n = 0
        for x in range(len(signal)):
            if (abs(signal[x])  > outliers):
                signal[x] = signal[x]/abs(signal[x]) * outliers #to get: sign * outliter
                n = n + 1
            else:
                continue
        output = pd.Series(signal)
        print (" %f% Outliers Detected"%(n/signal.size * 100))
        return output

        

    def transformation(self):
        #-------------Bandpass filter to theta, alpha, beta -----------------
        for signal in list(self.dataset):
            x = self.dataset[signal]
            originalX = x
            x = self.removeOutliers(x)
            x = self.baselineFilter(x)
            for i in range(len(BANDS)):
                lowcut = BANDS[i][1]
                highcut = BANDS[i][2]
                fs  = SAMPLEFREQUENCY
                bandpass_signal = self.bandpass_filter(x, lowcut, highcut, fs)
                # self.visualise([x,bandpass_signal],single = False)
                
                #-------------Sliding Windnow --------------------
                window_signal = self.slidingWindow(bandpass_signal, self.windowSize, self.overlap)
                # print window_signal
                # self.visualise([window_signal],single = False,fs = 1)
                #-------------Normalisation ----------------------
                #Move to models creation
                
                normalisation = window_signal
                #------------Insert into master_dataset------------
                column_name = signal +" "+ BANDS[i][0]
                self.master_dataset[column_name] = normalisation
  

    def assignStressLevel(self,ActualStresslevel=0,PerceivedStressLevel=0,insertList = 0):
        """Assign Stress Level to the master_dataset based on self.currentfile or insertlist
        
        Args:
            ActualStresslevel (int, optional): List of actualStress Level
            PerceivedStressLevel (int, optional): List of PerceivedStress Level
            insertList (int, optional): if there are Stress database to be used
        """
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

    def removeColumns(self, removeName = "Quality"):

        columnList = list(self.dataset)
        temp = []
        for x  in columnList:
            if(removeName in x):
                temp.append(x)
        self.dataset.drop(temp,axis = 1, inplace = True)        
        return 0 

    def find(self, word, textArray, word2= ""):
        output = []
        for x in textArray:
            # print(word, x,word2, word in textArray)
            if (word in x):
                # print ("word")
                if (word2 in x):
                    # print ("word2")
                    output.append(x)
        return output

    def featureCreation(self,INSERT_MASTER = True):
        THEATA = False
        electrodes = ["AF3","AF4","F7","F8", "F3","F4","T7","T8","P7","P8","O1","O2"]
        electrodes_pair = [["AF3","AF4"],["F7","F8"], ["F3","F4"], ["T7","T8"], ["P7","P8"], ["O1","O2"]]
        electrodes_group = [["Frontal",["F"]], ["Temporal", ["T"]], ["Parietal", ["P"]],["Occipital",["O"]]]
        electrodes_area = [["Left", ['3','7','1']],["Right",['4','2','8']]]
        summation = 0
        sa = 0
        sb = 0
        featureCreation  =  pd.DataFrame()
        for x in list(self.master_dataset):
            if ("alpha" in x):
                if isinstance(sa, int):
                    sa = self.master_dataset[x]
                else:
                    sa = sa + self.master_dataset[x]
            elif ("beta" in x):
                if isinstance(sa, int):
                    sb = self.master_dataset[x]
                else:
                    sb = sb + self.master_dataset[x]
            if isinstance(summation, int):
                summation = self.master_dataset[x]
            else:
                summation = summation + self.master_dataset[x]
            summation = summation/len(list(self.master_dataset))
        featureCreation["Bandpower"] = summation
        featureCreation["Bandpower alpha"] = sa
        featureCreation["Bandpower beta"] = sb
        for y in electrodes:
            alpha = self.master_dataset[self.find(y,list(self.master_dataset),BANDS[0][0])[0]]
            beta  = self.master_dataset[self.find(y,list(self.master_dataset),BANDS[1][0])[0]]
            if (THEATA):
              theta = self.master_dataset[self.find(y,list(self.master_dataset),BANDS[2][0])[0]]
            if len(BANDS)>3:
                gamma = self.master_dataset[self.find(y,list(self.master_dataset),BANDS[3][0])[0]]
                delta = self.master_dataset[self.find(y,list(self.master_dataset),BANDS[4][0])[0]]
                featureCreation["%s alpha/gamma"%y] = (alpha-gamma).div(alpha+gamma) #alpha / beta
                featureCreation["%s alpha/delta"%y] = (alpha-delta).div(alpha+delta) #theta / alpha
                featureCreation["%s beta/gamma"%y] = (beta-gamma).div(beta+gamma) #theta / beta
                featureCreation["%s beta/delta"%y] = (beta-delta).div(beta+delta) #alpha / beta
                featureCreation["%s theta/gamma"%y] = (theta-gamma).div(gamma+theta) #theta / alpha
                featureCreation["%s theta/delta"%y] = (delta-theta).div(delta+theta) #theta / beta
                featureCreation["%s gamma/delta"%y] = (gamma-delta).div(gamma+delta) #theta / beta
            featureCreation["%s alpha/beta"%y] = (beta-alpha).div(beta+alpha) #alpha / beta
            if (THEATA):
                featureCreation["%s theta/alpha"%y] = (alpha-theta).div(alpha+theta) #theta / alpha
                featureCreation["%s theta/beta"%y] = (beta-theta).div(beta+theta) #theta / beta        
        
        for band in BANDS:
            for x in electrodes_area:
                summation = 0 
                for y in x[1]:
                    y1 = self.find(y,list(self.master_dataset),band[0])[0]
                    if isinstance(summation, int):
                        summation = self.master_dataset[y1]
                    else:   
                        summation = summation + self.master_dataset[y1]
                if (x[0] == "Left"):
                    left = summation
                else:
                    right = summation
                column_name = x[0] + " " + band[0]
                featureCreation[column_name] = summation
            featureCreation["Left/Right %s"%band[0]] = left.div(right) 
                
        for band in BANDS:    
            temp = pd.DataFrame()
            for x in electrodes_group:
                y1 = self.find(x[1][0], list(self.master_dataset),band[0])
                summation = 0
                for y in y1:
                    if isinstance(summation, int):
                        summation = self.master_dataset[y]
                    else:
                        summation = summation + self.master_dataset[y]
                    
                column_name = x[0] + " " + band[0]
                featureCreation[column_name] = summation
                temp[x[0]]=(summation)
            for x in electrodes_group:
                
                featureCreation[x[0] +" "+band[0]+" index"] = temp[x[0]].div(temp.sum(axis =1),fill_value = -1)            


        for x in electrodes_pair:
            for band in BANDS:
                y1 = self.find(x[0], list(self.master_dataset),band[0])[0]
                y2 = self.find(x[1], list(self.master_dataset),band[0])[0]
                y3 = self.master_dataset[y1]-self.master_dataset[y2]
                column_name = x[0] + "-" + x[1] + " " + band[0]
                featureCreation[column_name] = y3
        #Normalised all feature - Move to normalisation
        # for x in list(featureCreation):
        #     featureCreation[x] = self.normalisation(featureCreation[x],self.scaler)       
        self.master_dataset = pd.concat([featureCreation,self.master_dataset],axis = 1)

    def visualise(self,x, time = 0, label = 1,single =True,fs = 128):
        
        if (time == 0):
            if (single):
                T = len(x) / fs
                nsamples = len(x)
            else:
                T = len(x[0])/fs
                nsamples = len(x[0])
        else :
             
            if single:
                nsamples = len(x)
            else:
                nsamples = len(x[0])
            T  = nsamples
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

    """
    
    Attributes:
        CVTRIGGER (bool): Flag to do cross validation
        dataset (DataFrame): dataset used to create the model   
        models (list): list of [Title of model, model]
        results (list): list of results from the cross validation
        seed (int): random number (123) used for classification
        X (TYPE): List of X variables
        Y (TYPE): List of Y variables (Actual Stress)
        Y2 (TYPE): List of Y variables (Perceived Stress)
    """

    def __init__(self, dataset, classifiers = ["LR","LDA","CART","NB"],y = 'Actual SL',y2 = 'Perceived SL', TRAIN = True, settings = {},normalise = False):
        self.y = [y,y2]
        self.dataset = dataset
        self.models = []
        self.CVTRIGGER = True
        self.Y = self.dataset.loc[:,y]
        self.Y2 = self.dataset.loc[:,y2]
        self.X = self.dataset
        self.X = self.X.drop(labels = [y,y2],axis = 1 )
        self.normalise = normalise
        if normalise:
            normalisation = self.normalisation(self.X,normalise)
            self.X = pd.DataFrame(normalisation,columns = list(self.X))
        time = 0
        self.seed = 123
        self.results = []
        self.mapper(classifiers,settings)
        if TRAIN:
            self.retrain(CVTRIGGER= self.CVTRIGGER,X_train=self.X,Y_train=self.Y)
        
    def normalisation(self,inputArray,typeOfNormalise):
        # typeOfNormalise= "robust_scale"
        if (typeOfNormalise == "min_max"):
            scaler = MinMaxScaler()
            normalise = scaler.fit_transform(inputArray)
        elif (typeOfNormalise == "normal"):
            normalise =sk_pp.scale(inputArray)
        elif (typeOfNormalise == 'QuantileTransformer'):
            scaler = QuantileTransformer()
            normalise = scaler.fit_transform(inputArray)
        elif (typeOfNormalise =='robust_scale'):
            try:
                rs = RobustScaler()
                normalise = rs.fit_transform(inputArray)
            except:
                print ("Rs failed")
                normalise = inputArray
        else:
            normalise = inputArray
        return normalise

    def reset(self):
        self.Y = self.dataset.loc[:,self.y[0]]
        self.Y2 = self.dataset.loc[:,self.y[1]]
        self.X = self.dataset
        self.X = self.X.drop(labels = self.y,axis = 1 )
        if self.normalise:
            normalisation = self.normalisation(self.X,self. normalise)
            self.X = pd.DataFrame(normalisation,columns = list(self.X))


    def votingEnsemble(self,estimators, X,Y,voting = "soft",weights = None):
        self.eclf = VotingClassifier(estimators=estimators, voting = voting,weights = weights)
        self.eclf.fit(X,Y)
        return 0

    def mapper(self,inputUser,settings):    
        for x in inputUser:
            if (x == "LR"):
                self.models.append(('LR', LogisticRegression()))
            elif (x == "LDA"):
                self.models.append(('LDA', LinearDiscriminantAnalysis(solver = 'svd',  n_components = 2)))
            elif (x == "KNN"):          
                self.models.append(('KNN', KNeighborsClassifier(n_neighbors=3,weights = "uniform",p = 1)))
            elif (x == "CART"):
                self.models.append(('CART', DecisionTreeClassifier(random_state = 123)))
            elif (x == "NB"):
                self.models.append(('NB', GaussianNB()))
            elif (x == "SVM"):
                self.models.append(('SVM', SVC(probability = True,C=1,kernel="rbf")))
            elif(x == "SVM_L"):
                self.models.append(("SVM_L", SVC(probability = True, kernel = "linear")))
            # elif (x == "SVM_L"):
            #     self.models.append(('SVM_L', LinearSVC()))
            elif (x == "RF"):
                self.models.append(('RF', RandomForestClassifier(random_state = 123)))

        for y in settings.keys():
            if (y == "PCA"):
                if (settings[y] > 0):
                    self.X = self.PCA(n=settings[y])
            elif (y in ["LR", "LDA", "KNN", "CART","NB","SVM", "SVM_L","RF"]):
                for x in self.models:
                    if (x[0] == y):
                        for a in settings[y].keys:
                            x[1].set_params(settings[y][a])

    def importanceRF(self):
        RF = None
        for x in self.models: 
            if x[0] == RF:
                RF = x[1]
                break
        if (RF == None):
            RF = RandomForestClassifier()
            RF.fit(self.X,self.Y)
            temp = sorted(zip(RF.feature_importances_,list(self.X)),reverse = True)
            for x in temp:
                print ("%s : %f"%(x[1],x[0]))
            return temp    
    

    def score(self, model, X, Actual_Y,model_title = "",showFigure = True,showReport = True):
        y_pred = model.predict(X)
        className = ['Class 0', 'Class 1', 'Class2']
        if showReport:
            print(model_title)
            print(classification_report(Actual_Y, y_pred))
            print("Accuracy: %f"%accuracy_score(Actual_Y,y_pred))
        if showFigure:
            cm=confusion_matrix(Actual_Y,y_pred)
            self.plot_confusion_matrix(cm,className,title = model_title)
        return accuracy_score(Actual_Y, y_pred)


    def crossValidation(self,model,name = "",scoring = "accuracy",X=0,Y=0):
        """Summary
        
        Args:
            model (TYPE): Description
            name (str, optional): Description
            scoring (str, optional): 'accuracy[default], average_precision, f1, precision, recall, roc_auc'
        
        Returns:
            TYPE: Description
        """
        if isinstance(X, (int,float)):
            X= self.X
            Y= self.Y
        kfold = model_selection.KFold(n_splits=2, random_state=self.seed)
        cv_results = model_selection.cross_val_score(model,X,Y, cv=kfold, scoring=scoring)
        self.results.append(cv_results)
        msg = "%s: mean: %f std: (%f)" % (name, cv_results.mean(), cv_results.std())
        print(msg)
        return cv_results

    def retrain(self,CVTRIGGER= True, Y = 0,Y_train = None,X_train = None ):
        

        for x in self.models:
            time = t.time()
            # print ("fitting: " + x[0])
            if isinstance(Y,int):
                if Y == 0: 
                    X = self.X
                    Y = self.Y
            elif isinstance(Y,str):    
                if Y == "Y2":
                    X = self.X
                    Y = self.Y2
                else:
                    X = X_train
                    Y = Y_train
            
            else:
                X = X_train
                Y = Y_train
            
            if (CVTRIGGER):
                self.crossValidation(x[1],x[0],X=X,Y=Y)
            else:
                x[1].fit(X,Y)
            # print( "Time Took: %d"%(t.time()-time))


    def PCA(self,FIGURE = True, n = 0, EXPLAIN = False, OUTPUT = False):
        import matplotlib.pyplot as plt
        if (FIGURE):
            pca = PCA(n_components=15)
            pca.fit(self.X)
            var= pca.explained_variance_ratio_
            var1=np.cumsum(np.round(pca.explained_variance_ratio_, decimals=4)*100)
            plt.plot(var1)
            plt.ylabel("Cumulative Proportion of Variance Explained")
            plt.xlabel("Principal Component")
            plt.show()
        if not(n==0):
            pca = PCA(n_components = n)
            if(EXPLAIN):
                pca.fit(self.X)
                i = np.identity(self.X.shape[1])
                coef = pca.transform(i)
                columns = []
                for x in range(n):
                    columns.append('PCA-'+str(x+1))
                output = pd.DataFrame(coef,columns = columns,index = self.X.columns )
                print(output)
                if OUTPUT:
                    output.to_csv("PCA-%i.csv"%n)
            return pca.fit_transform(self.X)
                    
    def transform(self,dataset, classifier = "default"):
        classifier = self.models[0]
        for x in models:
            if (x[0] == classifier):
                classifier = self.models[0]
                break
        return classifier.transform()


    def splitData(self,testingSize = 0.33,Y = "Y1",retrain = True,score = True):
        if Y == "Y1":
            Y = self.Y
        else:
            Y = self.Y2
        seed = 123
        self.X_train, self.X_test, self.Y_train, self.Y_test = model_selection.train_test_split(self.X,Y,test_size = testingSize,random_state = seed)    
        try:
            self.X_train.reset_index(drop = True)
            self.X_test.reset_index(drop = True)
            self.Y_train.reset_index(drop = True)
            self.Y_test.reset_index(drop = True)
        except:
            pass

        if retrain:
            self.retrain(CVTRIGGER = False,Y = "train",Y_train = self.Y_train,X_train = self.X_train)
        if score:
            output = []
            for x,y in self.models:
                output.append(self.score(y, self.X_test, self.Y_test,model_title = x,showFigure = False))
            return output

               

    def plot_confusion_matrix(self,cm, classes,normalize=False,title='Confusion matrix', cmap=plt.cm.Blues):
        """
        This function prints and plots the confusion matrix.
        Normalization can be applied by setting `normalize=True`.
        """
        if normalize:
            cm = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
            print("Normalized confusion matrix")
        else:
            print('Confusion matrix, without normalization')

        # print(cm)

        plt.imshow(cm, interpolation='nearest', cmap=cmap)
        plt.title(title)
        plt.colorbar()
        tick_marks = np.arange(len(classes))
        plt.xticks(tick_marks, classes, rotation=45)
        plt.yticks(tick_marks, classes)

        fmt = '.2f' if normalize else 'd'
        thresh = cm.max() / 2.
        for i, j in itertools.product(range(cm.shape[0]), range(cm.shape[1])):
            plt.text(j, i, format(cm[i, j], fmt),
                     horizontalalignment="center",
                     color="white" if cm[i, j] > thresh else "black")

        plt.tight_layout()
        plt.ylabel('True label')
        plt.xlabel('Predicted label')
        plt.show()

    def gridSearch(self,model,params,plot = False,output = ""):
        grid = model_selection.GridSearchCV(estimator=model, param_grid=params, cv=3,scoring = "accuracy")    
        grid.fit(self.X_train, self.Y_train)
        if (not(output == "")):
            results = pd.DataFrame(grid.cv_results_)
            results.to_csv(output)
        if plot:
            if (len(params) == 2):
                self.plot_grid_search(grid.cv_results_,grid_param_1 = params[params.keys()[1]], grid_param_2 = params[params.keys()[0]], name_param_1 = params.keys()[1], name_param_2 =params.keys()[0])
        return grid        

    def plot_grid_search(self,cv_results, grid_param_1, grid_param_2, name_param_1, name_param_2):
        # Get Test Scores Mean and std for each grid search
        scores_mean = cv_results['mean_test_score']
        scores_mean = np.array(scores_mean).reshape(len(grid_param_2),len(grid_param_1))

        scores_sd = cv_results['std_test_score']
        scores_sd = np.array(scores_sd).reshape(len(grid_param_2),len(grid_param_1))

        # Plot Grid search scores
        _, ax = plt.subplots(1,1)

        # Param1 is the X-axis, Param 2 is represented as a different curve (color line)
        for idx, val in enumerate(grid_param_2):
            ax.plot(grid_param_1, scores_mean[idx,:], '-o', label= name_param_2 + ': ' + str(val))
        ax.set_title("Grid Search Scores", fontsize=20, fontweight='bold')
        ax.set_xlabel(name_param_1, fontsize=16)
        ax.set_ylabel('CV Average Score', fontsize=16)
        ax.legend(loc="best", fontsize=15)
        ax.grid('on')
        plt.show()

def testWindowSize(path = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\HockLeng'):
    windowSize = [3,4,5,6,7,8,9,10]
    classifier = ["SVM"]
    # ['T7 alpha/beta', 'P8 alpha/beta']
    # ['Left/Right beta', 'Temporal alpha index']

    x1 = 'Left/Right beta'
    x2 = 'Temporal alpha index'
    pp = preprocessing(path,typepp = "folder",windowSize = 128*size,overlap = 128) 
    for size in windowSize:
        print("Current windowSize: %i"%size)
        

        models = model_creation(pp.master_datasetU,TRAIN = False,classifiers=classifier)
        # models.importanceRF()
        # X1 = models.dataset.loc[:,x1]
        # X2 = models.dataset.loc[:,x2]
        # # Y = models.Y
        # X = pd.concat([X1,X2],axis = 1)
        # models.X = X
        models.splitData(score= True)

def mainv5():
    subjects = ["Pauline", "Rohaizad", "HockLeng","Lincoln","WeiJuan"]
    cwd = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\'
    x1 = 'Left/Right alpha'
    x2 = 'Left/Right beta'
    range1 = []
    for x in range(-5,5):
        range1.append (0.1**x )
    parametersSVM = {'kernel':('linear', 'rbf'), 'C':range1}
    for subject in subjects:
        print (subject)
        path = cwd + subject
        # pp = preprocessing(path,typepp = "folder",windowSize = 128*3,overlap = 128,scaler = "normal") 
        # models = model_creation(pp.master_datasetU,TRAIN = True,classifiers= ["RF","SVM"])
        pp = preprocessing(path,typepp = "folder",windowSize = 128*3,overlap = 128,scaler = "None")
        models = model_creation(pp.master_datasetU,TRAIN = False,classifiers= ["LR"])
        # orginalX = models.X
        # for x in range(5,40,5):
        #     models.X = orginalX
        #     models.X = models.PCA(n=x,FIGURE = False)  
        #     score = models.splitData(score= False, retrain = True)    
        #     print (x, score)

        # models.importanceRF()
        # # models.models[0][1].C = 1000
        option = [x1,x2]
        X1  = models.X.loc[:,x1]
        X2 = models.X.loc[:,x2]
        # Y = models.Y
        models.X = pd.concat([X1,X2],axis = 1)
        # # models.Y = models.Y2
        models.splitData(score=False,retrain = False,) 
        models.retrain(CVTRIGGER = False, Y = 0)
        models.score(models.models[0][1], models.X_test, models.Y_test,showFigure = False)
        import advancedAnalysis
        advancedAnalysis.logistPlot(model = models.models[0][1] ,X1 = models.X_test.iloc[:,0], X2 = models.X_test.iloc[:,1], Y = models.Y_test)

def mainv4():
    subjects = ["Pauline", "Rohaizad", "HockLeng","Lincoln","WeiJuan"]
    cwd = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\'
    # option = ['Left beta', 'Frontal beta']
    # option = ['Frontal', 'FC6 Value gamma']
    option = ['Left/Right alpha', 'F3-F4 alpha']
    x1 = option[0]
    x2 =  option[1]

    range1 = []
    for x in range(-5,5):
        range1.append (0.1**x )
    parametersSVM = {'kernel':('linear', 'rbf'), 'C':range1}
    for subject in subjects:
        print (subject)
        path = cwd + subject
        # mainv2(path)
        # mainv2(path = path, outputFile = "C:\\Users\\weiji\\Desktop\\fyp\\results\\"+ subject +"Final.csv",ppFile ="C:\\Users\\weiji\\Desktop\\fyp\\results\\"+ subject +"pp1.csv" )
        pp = preprocessing(path,typepp = "folder",windowSize = 128*3,overlap = 128,scaler = "None") 
        models = model_creation(pp.master_datasetU,TRAIN = False,classifiers= ["RF"],normalise = "robust_scale")
        output = models.splitData(score= True,retrain = True)
        # # # pp = preprocessing(path,typepp = "folder",windowSize = 128*3,overlap = 128,scaler = "None") 
        # # # models = model_creation(pp.master_datasetU,TRAIN = False,classifiers= ["LR"])
        # # # orginalX = models.X
        # # # for x in range(5,40,5):
        # # #     models.X = orginalX
        # # #     models.X = models.PCA(n=x,FIGURE = False)  
        # # #     score = models.splitData(score= False, retrain = True)    
        # # #     print (x, score)

        
        # # # # models.models[0][1].C = 1000
        # # # option = [x1,x2]
        # X1  = models.X.loc[:,x1]
        # X2 = models.X.loc[:,x2]
        # # # # Y = models.Y
        # models.X = pd.concat([X1,X2],axis = 1)
        # # # # # models.Y = models.Y2
        # models.splitData(score=False,retrain = False,) 
        # models.retrain(CVTRIGGER = False, Y = 0)
        # models.score(models.models[0][1], models.X_test, models.Y_test,showFigure = False)
        # import advancedAnalysis

        # advancedAnalysis.logistPlot(model = models.models[0][1] ,X1 = models.X_test.iloc[:,0], X2 = models.X_test.iloc[:,1], Y = models.Y_test,title = subject, axisTitle = option)
        # # print (models.models[0][1],models.X_test.loc[:,x1],models.X_test.loc[:,x2],models.Y_test,[subject],option)
        # advancedAnalysis.main(inputModels = [models.models[0][1]] ,X0 = models.X_test.loc[:,x1], X1 = models.X_test.loc[:,x2], Y = models.Y_test,titles  = [subject],axisTitle = option)
        # mainv3(path = path,option = ['T7 beta/alpha','P8 beta/alpha'], titles = [subject])
        # mainv3(path = path,option = ['Left/Right alpha', 'Left/Right gamma'], titles = [subject])
        # mainv3(path = path,option = ['Temporal alpha index', 'Frontal gamma index'], titles = [subject])
        # scaler = ["none","normali","min_max","robust_scale","QuantileTransformer"]
        scaler = ["normal"]
        classifiers = ["SVM","RF","KNN"]
        # testScaler(pp, scaler, classifiers)

        # testWindowSize(path)
        # inputRange = range(2,16)  
        # outputFile = "C:\\Users\\weiji\\Desktop\\fyp\\results\\"+ subject +"PCA.csv"
        # testPCA(pp, inputRange, classifiers, outputFile)


        # # pp = preprocessing(path,typepp = "folder",windowSize = 128*3,overlap = 128,scaler = "normal") 
        # models = model_creation(pp.master_datasetU,TRAIN = True,classifiers= ["LR", "LDA", "KNN", "CART","NB","SVM", "SVM_L","RF"],normalise = "QuantileTransformer")
        # x1 = 'T7 alpha/beta'
        # x2 = 'P8 alpha/beta'
        # X1 = models.dataset.loc[:,x1]
        # X2 = models.dataset.loc[:,x2]
        # Y = models.Y
        # models.X = pd.concat([X1,X2],axis = 1)

        # models.splitData(score= False,retrain = False)
        # models.retrain(CVTRIGGER = False, Y = "train", Y_train = models.Y_train, X_train = models.X_train)
        # for x in range(len(models.models)):
        #     score = models.score(showFigure = False,model = models.models[x][1], X = models.X_test ,Actual_Y = models.Y_test,showReport = False)
        #     print ("%s : %f"%(models.models[x][0],score))
        # SVM = models.models[5][1]
        # models.gridSearch(SVM, parametersSVM,plot = False, output = subject + ".csv")    

def mainv2(path = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\WeiJuan',outputFile = "Combination1.csv",ppFile = "pp.csv"):

    classifier = ["LR", "LDA", "KNN", "CART","NB","SVM", "SVM_L","RF"]
    pp = preprocessing(path,typepp = "folder",windowSize = 128*3,overlap = 128,scaler = "none") 

    pp.master_datasetU.to_csv(ppFile)
    print ("Number of variables: %i"%len(pp.master_datasetU))
    models = model_creation(pp.master_datasetU,TRAIN = False,classifiers= ["LR", "LDA", "KNN", "CART","NB","SVM", "SVM_L","RF"],normalise = "normal")
    originalX = models.X
    print originalX.describe()
    combination = choose2(list(models.X))
    print ("Number of combination: %i"%len(combination))
    
    selectedModels = [models.models[5],models.models[0],models.models[-1]]
    # selectedModels = [models.models[1]] #LDA 
    # selectedModels = [models.models[5]] #SVM 
    # selectedModels = [models.models[0]]
    models.models = selectedModels
    
    output = pd.DataFrame()
    output["Combination"] = combination
    originalX.to_csv("Rs.csv")
    for x in range(len(selectedModels)):
        n= 0
        outputScore = []
        print("----------------",models.models[x][0],"-------------")
        for option in combination:
            if (n%100 == 0):
                print n
            x1 = option[0]
            x2 = option[1]
            X1 = originalX.loc[:,x1]
            X2 = originalX.loc[:,x2]
            Y = models.Y
            models.X = pd.concat([X1,X2],axis = 1)
            models.splitData(score= False,retrain = False)
            models.retrain(CVTRIGGER = False, Y = "train", Y_train = models.Y_train, X_train = models.X_train)
            
            score = models.score(showFigure = False,model = models.models[x][1], X = models.X_test ,Actual_Y = models.Y_test,showReport = False)
            n = n +1
            outputScore.append(score)
        output[models.models[x][0]] = outputScore

    # output["Score"] = outputScore
    output.to_csv(outputFile)
    return output

def choose2(array):
    output =[]
    for x in range(len(array)):
        for y in range(x,len(array)):
            if x==y:
                continue
            output.append([array[x],array[y]])
    return output

def testScaler(pp ,scaler ,classifiers,outputFile = ""):
    df = pd.DataFrame()
    output = []
    temp1 =  []
    for scale in scaler:
        print("-------------%s--------------"%scale)
        models = model_creation(pp.master_datasetU,TRAIN = True,classifiers= classifiers,normalise = scale)
        models.splitData(score= False)    
        for x in models.models:
            score = models.score(x[1], models.X_test, models.Y_test,model_title = x[0],showFigure = False)
            output.append(score)
            temp1. append("%s %s"%(scale,x[0]))
    df["Parameters"] = temp1
    df["Score"] = output
    if (not(outputFile == "")):
        df.to_csv(outputFile)
    return df

def testPCA(pp,inputRange,classifier,outputFile):
    df = pd.DataFrame()
    output = []
    temp1 =  []
    models = model_creation(pp.master_datasetU,TRAIN = True,classifiers= classifier,normalise = "normal")
    # models.PCA()
    for currentN in inputRange:
        print("-------------%s--------------"%currentN)    
        models.X = models.PCA(n=currentN,FIGURE = False)
        models.splitData(score= False)    
        for x in models.models:
            score = models.score(x[1], models.X_test, models.Y_test,model_title = x[0],showFigure = False)
            output.append(score)
            temp1.append("%s %s"%(currentN,x[0]))
        models.reset()    

    df["Parameters"] = temp1
    df["Score"] = output
    if (not(outputFile == "")):
        df.to_csv(outputFile)
    return df    

def mainAnalysis(path = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\Rohaizad'):
    pp = preprocessing(path,typepp = "folder",windowSize = 128*3,overlap = 128) 
    models = model_creation(pp.master_datasetU,TRAIN = False,classifiers= ["LR", "LDA", "KNN", "CART","NB","SVM", "SVM_L","RF"])
    print("-------------Original------------")
    models.splitData(score= True)
    for x in models.models:
        models.score(x[1], models.X_test, models.Y_test,model_title = x[0],showFigure = False)
    print("-----------RandomForest importanceRF--------------")
    models.importanceRF()
    print("-----------Ensemble--------------")
    # selection = ['NB','SVM','KNN']
    # newModel = [models.models[-3],models.models[-2],models.models[2]]
    selection = ['SVM','SVM_L','RF']
    newModel = [models.models[-3],models.models[-2],models.models[-1]]
    params = {'SVM__kernel':('linear', 'rbf'), 'SVM__C':range(1,10),'KNN__weights':('distance', 'uniform'), 'KNN__p':[1, 2]}
    models.votingEnsemble(newModel,models.X_train, models.Y_train,weights = [1,2,1], voting = "soft" )
    models.score(models.eclf, models.X_test, models.Y_test)
    print("---------------------PCA n = 10-------------------")
    models.X = models.PCA(n=10)   
    models.splitData(score = True)
    for x in models.models:
        models.score(x[1], models.X_test, models.Y_test,model_title = x[0],showFigure = False)

#----------------GridSearch With Ensemble----------
    # parametersSVM = {'kernel':('linear', 'rbf'), 'C':[1, 10]}
    # parametersKNN = {'weights':('distance', 'uniform'), 'p':[1, 2]}
    # grid = model_selection.GridSearchCV(estimator=models.eclf, param_grid=params, cv=3,scoring = "accuracy")    
    # grid.fit(models.X_train, models.Y_train)
    # results = pd.DataFrame(grid.cv_results_)
    # results.to_csv("GridSearchResult")
    
#--------------StandAlong gridsearch-------------
    # SVM = models.models[-2][1]
    # range1 = []
    # for x in range(-5,5):
    #     range1.append (0.1**x )
    # parametersSVM = {'kernel':('linear', 'rbf'), 'C':range1}
    # grid  = models
    # models.gridSearch(SVM, parametersSVM,plot = True)
    # # models.plot_grid_search(cv_results, grid_param_1, grid_param_2, name_param_1, name_param_2)


#----------ensemble-------------
    # newModel = [models.models[-3],models.models[-2],models.models[2]]
    # for x in newModel:
    #     print x[0]
    # models.votingEnsemble(newModel,models.X_train, models.Y_train,weights = [1,2,1])
    # models.score(models.eclf, models.X_test, models.Y_test)

#-----------if RF X[1],X[0] is used---------
    # for x in models.models:
    #     models.score(x[1], models.X_test, models.Y_test,model_title = x[0])
    # print(models.X.describe())
    # print(models.Y.describe())
    
    # print("RF[1],RF[0] used")
    # models.importanceRF()
    # x1 = "O2 theta/beta"
    # x2 = "O2 alpha/gamma"

    # X1 = models.dataset.loc[:,x1]
    # X2 = models.dataset.loc[:,x2]
    # Y = models.Y
    # X = pd.concat([X1,X2],axis = 1)
    # models.retrain(CVTRIGGER = True,Y = 2,Y_train = Y,X_train = X)
    # for x in models.models:
    #     models.score(x[1], models.X_test, models.Y_test,model_title = x[0],showFigure = False)
#-----------if PCA is used---------------

    # models.reset()
    
    # C=1.0
    # # import advancedAnalysis 
    # from sklearn import svm
    # model1 = (svm.SVC(kernel='linear', C=C),
 #          svm.LinearSVC(C=C),
 #          svm.SVC(kernel='rbf', gamma=0.7, C=C),
 #          svm.SVC(kernel='poly', degree=3, C=C))
    # model1 = (clf.fit(X, Y) for clf in model1)
    # titles = ('SVC with linear kernel',
 #          'LinearSVC (linear kernel)',
 #          'SVC with RBF kernel',
 #          'SVC with polynomial (degree 3) kernel')


    #advancedAnalysis.main(models = model1, titles = titles, X0 = X1, X1 = X2, Y=Y)


    # pickleObject(models, "Harshit_model_21-2-18_NB")
    # pickleObject(models,"7-2-18_NB_LDA_KNN")
    # visualise([f2[0].beta_band,f2[1].beta_band,f2[2].beta_band,f2[3].beta_band],single = False, label = [f2[0].name,f2[1].name,f2[2].name,f2[3].name])

    # #f1p.from_array(f1[0].beta_band)
    print("completed")
    return models

def showDiagram(sig,win,filtered,titles):
    import matplotlib.pyplot as plt
    fig, (ax_orig, ax_win, ax_filt) = plt.subplots(3, 1, sharex=True)
    ax_orig.plot(sig)
    ax_orig.set_title(titles[0])
    ax_orig.margins(0, 0.1)
    ax_win.plot(win)
    ax_win.set_title(titles[1])
    ax_win.margins(0, 0.1)
    ax_filt.plot(filtered)
    ax_filt.set_title(titles[2])
    ax_filt.margins(0, 0.1)
    fig.tight_layout()
    fig.show()

# path = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\Rohaizad'
# # path1 = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\Abhishek\\Abhishek_26_EEG Data (Testing 1).csv'
   
# pp = preprocessing(path,typepp = "folder",windowSize = 128*5,overlap = 128,scaler = "normal") 
# utilities.pickleObject(pp, "Rohaizad_pp")
# pp = utilities.unpickle("Rohaizad_pp")
# models = model_creation(pp.master_datasetU,TRAIN = True,classifiers= ["LR", "LDA", "KNN", "CART","NB","SVM", "SVM_L","RF"])
# # print(models.X.describe())
# # print(models.Y.describe())


# models.importanceRF()
def mainv3(path = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\Rohaizad',option=[],titles = ["SVM"]):
    import advancedAnalysis
    classifier = ["LR", "LDA", "KNN", "CART","NB","SVM", "SVM_L","RF"]
    pp = preprocessing(path,typepp = "folder",windowSize = 128*3,overlap = 128,scaler = "None") 
    pp.master_datasetU.to_csv("pp_v2.csv")
    
    print ("Number of variables: %i"%len(pp.master_datasetU))
    models = model_creation(pp.master_datasetU,TRAIN = False,classifiers= ["LR", "LDA", "KNN", "CART","NB","SVM", "SVM_L","RF"])
    models.models = [models.models[5]]
    # models.models[0][1].kernel = "linear"
    models.models[0][1].C = 1000
    x1 = option[0]
    x2 = option[1]
    X1 = models.dataset.loc[:,x1]
    X2 = models.dataset.loc[:,x2]
    Y = models.Y
    models.X = pd.concat([X1,X2],axis = 1)
    models.splitData(score= False,retrain = False)
    models.retrain(CVTRIGGER =   False, Y = "train", Y_train = models.Y_train, X_train = models.X_train)
    score = models.score(showFigure = False,model = models.models[0][1], X = models.X_test ,Actual_Y = models.Y_test,showReport = True) 
    advancedAnalysis.main(inputModels = [models.models[0][1]], titles = titles,X0 = models.X_test.iloc[:,0], X1 = models.X_test.iloc[:,1], Y = models.Y_test,axisTitle = option)

if __name__ == "__main__":
    mainv4()
    # mainv2()
    # testWindowSize()
    # mainv3(option = ['T7 alpha/beta','P8 alpha/beta'])
    # x1 = 'T7 alpha/beta'
    # x2 = 'P8 alpha/beta'
    # mainv4()
