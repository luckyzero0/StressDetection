import time




def slidingWindow(inputArray, windowSize, overlap):
        step = windowSize
        curX = 0
        filtered = []
        temp  = []
     #    try:
	    #     for x in inputArray:
	    #         temp.append(x[0])
	    #         inputArray = temp
	    # except:
	    # 	pass
    
        for x in range(windowSize-overlap,len(inputArray),windowSize-overlap):
            temp = convolve(inputArray[curX:x], hanning(self.windowSize))
            curX = x
            filtered.extend(temp)
        return filtered