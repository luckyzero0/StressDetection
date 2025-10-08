from analysis import *


cwd = os.getcwd() + "\\ExperimentalData"
path = 'C:\\Users\\weiji\\Desktop\\fyp\\ExperimentalData\\Harshit\\'	
def windowTest():

	windowList= [128,256, 512, 1280] #0.5,1,2, 5s
	windowSize = 128 * 2 #128 == 0.5s
	pp = preprocessing(path,typepp = "folder", windowSize = 1280)	
	pickleObject(pp, "pp_22_02_18_1280")
	#inputData = cwd + "\\Harshit\\" +"pp_22_02_18"
	#pp = unpickle(inputData)
	classifiers = ["LDA","KNN","CART","NB","SVM","SVM_L","RF"]
	classifiersTEST1 = ["LDA","KNN","CART","NB","RF"]
	classifiersTEST2 = ["SVM", "SVM_L"]

	mc = model_creation(pp.master_datasetU, classifiers = classifiersTEST1 )
	outputPath = "mc_1280_T1"
	pickleObject(mc, outputPath)

#def PCATest():
inputData = cwd + "\\Harshit\\" +"pp_22_02_18"
pp = unpickle(inputData)
classifiersTEST1 = ["LDA","KNN","CART","NB","RF"]
classifiersTEST2 = ["SVM_L"]
mc = model_creation(pp.master_datasetU,classifiers = classifiersTEST2,TRAIN = False)
temp = mc.X

mc.PCA(FIGURE = False, n = 2, EXPLAIN = True, OUTPUT = True)
# for x in range(2,9):
# 	print ("Current PCA = %d"%x)
# 	mc.X = temp
# 	mc.X = mc.PCA(FIGURE = False,n = x,explain = True)

	



