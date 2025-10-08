import os
import pickle
# import analysis

cwd = os.getcwd() + "\\ExperimentalData"

def pickleObject(Object, outputPath):
	if ((not("pkl" in outputPath)) | (not ("pickle" in outputPath))):
		outputPath = outputPath + ".pkl"
	output = open(outputPath, 'w')
	pickle.dump(Object, output)
	output.close()
	return 0

def unpickle(outputPath):
	if ((not("pkl" in outputPath)) | (not ("pickle" in outputPath))):
		outputPath = outputPath + ".pkl"
	print (outputPath)
	outputFile = open(outputPath, 'r')
	output = pickle.load(outputFile)
	outputFile.close()
	return output

def StressLeveltoText(outputFile,fileName,stressLevel,perceivedSL):
		print(outputFile,fileName,stressLevel,perceivedSL)
		try: 
			f = open(outputFile,'a')
		except: 
			print ("unable to open file")
		if(isinstance(fileName, str)):
			f.write("%s - Actual Stress:%d     Perceived Stress:%d\n"%(fileName,stressLevel, perceivedSL))
			f.close()
			return 0 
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

def insertlog(stringToBeInput,folderpath = cwd,fileName = "Details.txt"):
	if ("src" in folderpath):
		index = folderpath.find("src")
		temp = folderpath[:index-1] + folderpath[index+3:]
		folderpath = temp

	if (folderpath == ""):
		folderpath = cwd
	if (folderpath[-2:] != "\\"):
		folderpath = folderpath + "\\"
	if (fileName[-4:] != ".txt"):
		fileName = fileName + ".txt"
	path = folderpath+fileName
	print(stringToBeInput,path)
	try: 
		f = open(path,'a')
		f.write("%s\n"%stringToBeInput)
		f.close()
	except: 
		print ("unable to open log file")
	
	
	return 0 
def checkIfSRC():
	if ("src" in os.getcwd()):
		os.chdir(os.path.dirname(os.getcwd()))
# if __name__ == '__main__':
# 	insertlog("Testing1")
# 	insertlog("Testing2")
checkIfSRC()