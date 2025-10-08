from emotivControl import emotivControl_RealTime
from sklearn.svm import LinearSVC
from emokit import sensors 
import Tkinter
from tkinter.filedialog import askopenfilename
import utilities
import time as t
from sklearn import model_selection
import pickle
import os
import glob
import pandas as pd
import numpy as np
from scipy.signal import butter,lfilter,cheby2,convolve, hanning

from scipy.signal import freqz
from sklearn.preprocessing import MinMaxScaler, RobustScaler
import sklearn.preprocessing as sklearnpp
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from StringIO import StringIO
from sklearn.decomposition import PCA
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2TkAgg

from sklearn.preprocessing import normalize
SAMPLEFREQUENCY = 128
utilities.checkIfSRC()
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
    low = lowcut / nyq
    high = highcut / nyq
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
    b,a = cheby2(order,rs,[low,high], btype = 'band')  
    return b,a 

def importCSV(csvFileName):
    """importCSV from a fileName
    
    Args:
        csvFileName (TYPE): Description
    
    Returns:
        TYPE: Description
    """
    print (csvFileName)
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
        self.BANDS = [[4,8],[8,13],[14,26]]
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
        if (not(self.stressList == -1)):
            if (self.stressList.isinstance("str")):
                self.stressList =utilities.phaseStressLevel(self.stressList, filename= True)

        elif((self.stressList == -1) & ((typepp == "folder"))):
            current = os.getcwd()
            os.chdir(self.csvFileName)
            result = [i for i in glob.glob('*.{}'.format('txt'))]
            for i in result:
                if ("Details" in i):
                    result.remove(i)
            self.stressList = utilities.phaseStressLevel(result[0], filename= True)
            os.chdir(current)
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
            self.transformation(SLICE=False)
            self.featureCreation()
        #   print (len(list(self.master_dataset)))
            
    def folderpp(self): 
        current = os.getcwd()
        os.chdir(self.csvFileName)
        result = [i for i in glob.glob('*.{}'.format('csv'))]
        frame = []
        index = 0 
        for x in result:
            self.signals = []
            if (self.checkFile(x)):
                continue
            self.currentFile = [x,index]
            self.dataset = importCSV(x)
            for y in self.LISTOFREMOVE:
                self.removeColumns(y) #remove all the unnessary columns
            self.transformation() #BPF into Beta, Theta, Delta 
            
            #Insert Stress Level
            if not(self.stressList == -1):                  
                self.assignStressLevel(ActualStresslevel=0,PerceivedStressLevel=0,insertList = self.stressList)

            #feature Creation                   
            if self.FEATURECREATION:
                self.featureCreation(INSERT_MASTER = True)  

            #insert dataset into frame and reset variables  
            
            temp = self.master_dataset 
            frame.append(temp)  
            self.master_dataset = pd.DataFrame()
            self.dataset = 0
            index = index + 1
            print ("-----")
        print ("frame: %d"%len(frame))
        self.master_datasetU=pd.concat(frame)
        # print(list(self.master_datasetU))
        print(self.master_datasetU.describe())
        os.chdir(current)

    def filepp(self):       
        #self.currentFile = x
        self.dataset = importCSV(self.csvFileName)
        for x in self.LISTOFREMOVE:
            self.removeColumns(x)
        self.transformation()
        if not(self.stressList == -1):
                self.assignStressLevel(self.stressList)

        #feature Creation
        if (self.featureCreation):
            print("Creating features")
            self.featureCreation()
            print(self.master_dataset.describe())
    
    def checkFile(self,x):
        for z in self.exceptionalFiles:
            if(z in x):
                return True
        return False

    def bandpass_filter(self, data, lowcut, highcut, fs, order=5, type = "cheby2"):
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
        for x in range(0,len(inputArray),windowSize):
            startNumber = x-overlap
            if (startNumber+windowSize >len(inputArray)):
                break
            if(startNumber<0):
                startNumber = 0
            temp = convolve(inputArray[startNumber:startNumber+windowSize], hanning(self.windowSize))
            temp1 = temp[windowSize]
            # print("temp:",temp1)
            filtered.append(temp1)
        # print len(filtered)
        return filtered



    def transformation(self,SLICE = True,SLIDE = True):
        #--------------Normalisation------------
        for x in range(len(list(self.dataset))):
            if (self.scaler == "min_max"):
                self.scaler = MinMaxScaler()
                normalise = self.scaler.fit_transform(self.dataset.iloc[: ,x])
            if (self.scaler == "normal"):
                normalise = normalize(self.dataset.iloc[:,x])
            elif(self.scaler == "none"):
                normalise = self.dataset.iloc[:,x]
            else:
                normalise = sklearnpp.scale(self.dataset.iloc[:,x])
        #-------------Bandpass filter to theta, alpha, beta -----------------
            signal = Signal(name = ((list(self.dataset))[x]))
            for i in range(len(self.BANDS)):
                lowcut = self.BANDS[i][0]
                highcut = self.BANDS[i][1]
                fs  = SAMPLEFREQUENCY
                y = self.bandpass_filter(normalise, lowcut, highcut, fs , order = 8)
                if SLIDE:
                    filtered = self.slidingWindow(y,self.windowSize,self.overlap)
                else:
                    filtered = convolve(y, hanning(self.windowSize)) # to ensure that the window is fully covered
                    if SLICE:
                        filtered = filtered[self.windowSize-1:-self.windowSize]
                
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
                    continue
                elif(y.name.find(x[1])>=0):
                    temp2 = y
                    continue
            if (temp1 == 0) or (temp2 == 0):
                print ("unable to find %s and %s"%(x[0],x[1]))
                print("list of variables : ")
                for y in self.signals:
                    print(y.name)
            else:       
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
                        signal.sumSignal(y)
                        break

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
    
    def visualise(x, time = 0, label = 1,single =True):
        import matplotlib.pyplot as plt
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

    """Summary
    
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
        self.dataset = dataset
        self.models = []
        self.CVTRIGGER = True
        self.Y = self.dataset.loc[:,y]
        self.Y2 = self.dataset.loc[:,y2]
        self.X = self.dataset
        self.X = self.X.drop(labels = [y,y2],axis = 1 )
        if normalise:
##            self.X = pd.DataFrame(normalize(self.X,axis = 0, return_norm = False),columns = list(self.X))
            rs = RobustScaler()
            self.X = pd.DataFrame(rs.fit_transform(self.X),columns = list(self.X))
            print (self.X.describe())
        time = 0
        self.seed = 123
        self.results = []
        self.mapper(classifiers,settings)
        if TRAIN:
            self.retrain(self.CVTRIGGER)

    def mapper(self,inputUser,settings):    
        for x in inputUser:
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
                self.models.append(('SVM_RBF', SVC(probability = True)))
            elif (x == "SVM_L"):
                self.models.append(('SVM_L', LinearSVC()))
            elif (x == "RF"):
                self.models.append(('RF', RandomForestClassifier()))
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

    def crossValidation(self,model,name = ""):
        scoring = 'accuracy'
        kfold = model_selection.KFold(n_splits=10, random_state=self.seed)
        cv_results = model_selection.cross_val_score(model,self.X, self.Y, cv=kfold, scoring=scoring)
        self.results.append(cv_results)
        msg = "%s: mean: %f std: (%f)" % (name, cv_results.mean(), cv_results.std())
        print(msg)
        return cv_results

    def retrain(self,CVTRIGGER= True, Y = True):
        for x in self.models:
            time = t.time()
            print ("fitting: " + x[0])
            if Y: 
                x[1].fit(self.X,self.Y)
            else:
                x[1].fit(self.X,self.Y1)
            if (CVTRIGGER):
                self.crossValidation(x[1],x[0])
            print( "Time Took: %d"%(t.time()-time))

    def PCA(self,FIGURE = True, n = 0, EXPLAIN = False, OUTPUT = False):
        import matplotlib.pyplot as plt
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

                    
    def transform(dataset, classifier = "default"):
        classifier = self.models[0]
        for x in models:
            if (x[0] == classifier):
                classifier = self.models[0]
                break
        return classifier.transform()

if __name__ == "__main__":
    path = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\Rohaizad'
    path1 = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\Abhishek\\Abhishek _26_EEG Data (Testing 1).csv'

    #pp = preprocessing(path1)
    pp = preprocessing(path,typepp = "folder",windowSize = 128*3,overlap = 128,scaler = "None") 
    # d1 = pp.dataset[[5]]
    # d1 = d1.reset_index(drop = True)
    # pp.scaler = MinMaxScaler()
    # d2 = pp.scaler.fit_transform(d1)
    # d3 = pp.bandpass_filter(d2,pp.BANDS[0][0],pp.BANDS[0][1],128,order =8)
    # temp = []
    # for x  in d3:
    #   temp.append(x[0])
    # print(len(temp))
    # d3 = temp
    # print(len(d3))
    # d4 = pp.slidingWindow(d3, 640, 128)
    # print(len(d4))
    # # util.pickleObject(pp, "7-2-18_pp")
    #utilities.pickleObject(pp,"7-3-18-Rohaizad")
    # pp = utilities.unpickle("7-3-18-Rohaizad")
    # # # print list(pp.master_datasetU)
    # # # agg.dashboard_init()
    # # print len(list(pp.master_datasetU))
    print("--------------")
    models = model_creation(pp.master_datasetU,TRAIN = True,classifiers= ["LR", "LDA", "KNN", "CART","NB","SVM", "SVM_L","RF"],normalise = True)
    # print(models.X.describe())
    # print(models.Y.describe())
    

    models.importanceRF()
    # x1 = "AF3 Value theta_band"
    # x2 = "O2 Value theta_band"
    # X1 = models.dataset.loc[:,x1]
    # X2 = models.dataset.loc[:,x2]
    # Y = models.Y
    # X = pd.concat([X1,X2],axis = 1)

    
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
