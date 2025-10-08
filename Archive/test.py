import numpy as np
import matplotlib.pyplot as plt

def histrogramAnimation():
    plt.ion()
    mu, sigma = 100, 15
    fig = plt.figure()
    x = mu + sigma*np.random.randn(10000)
    n, bins, patches = plt.hist(x, 50, normed=1, facecolor='green', alpha=0.75)
    for i in range(50):
        x = mu + sigma*np.random.randn(10000)
        n, bins = np.histogram(x, bins, normed=True)
        for rect,h in zip(patches,n):
            rect.set_height(h)
        fig.canvas.draw()

def dynamicGraphing():
	x=0
	y=0 

	fig=plt.figure(1)
	ax=fig.add_subplot(111)
	ax.set_xlim(0,10)
	ax.set_ylim(0,10)
	line,=ax.plot(x,y,'ko-')
	for i in range(20):

		if(i>5):
			ax.set_xlim(i-5,i+5)
			ax.set_ylim(i-5,i+5)
		x = np.concatenate((line.get_xdata(),[i]))
		y = np.concatenate((line.get_ydata(),[i]))
		line.set_data(x,y)
		plt.pause(0.5)

# The code for changing pages was derived from: http://stackoverflow.com/questions/7546050/switch-between-two-frames-in-tkinter
# License: http://creativecommons.org/licenses/by-sa/3.0/	

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2TkAgg
from matplotlib.figure import Figure

import tkinter as tk
from tkinter import ttk


LARGE_FONT= ("Verdana", 12)


class SeaofBTCapp(tk.Tk):

    def __init__(self, *args, **kwargs):
        
        tk.Tk.__init__(self, *args, **kwargs)

        # tk.Tk.iconbitmap(self, default="clienticon.ico")
        tk.Tk.wm_title(self, "Sea of BTC client")
        
        
        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand = True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        for F in (StartPage, PageOne, PageTwo, PageThree):

            frame = F(container, self)

            self.frames[F] = frame

            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(StartPage)

    def show_frame(self, cont):

        frame = self.frames[cont]
        frame.tkraise()

        
class StartPage(tk.Frame):

    def __init__(self, parent, controller):
        tk.Frame.__init__(self,parent)
        label = tk.Label(self, text="Start Page", font=LARGE_FONT)
        label.pack(pady=10,padx=10)

        button = ttk.Button(self, text="Visit Page 1",
                            command=lambda: controller.show_frame(PageOne))
        button.pack()

        button2 = ttk.Button(self, text="Visit Page 2",
                            command=lambda: controller.show_frame(PageTwo))
        button2.pack()

        button3 = ttk.Button(self, text="Graph Page",
                            command=lambda: controller.show_frame(PageThree))
        button3.pack()


class PageOne(tk.Frame):

    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        label = tk.Label(self, text="Page One!!!", font=LARGE_FONT)
        label.pack(pady=10,padx=10)

        button1 = ttk.Button(self, text="Back to Home",
                            command=lambda: controller.show_frame(StartPage))
        button1.pack()

        button2 = ttk.Button(self, text="Page Two",
                            command=lambda: controller.show_frame(PageTwo))
        button2.pack()


class PageTwo(tk.Frame):

    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        label = tk.Label(self, text="Page Two!!!", font=LARGE_FONT)
        label.pack(pady=10,padx=10)

        button1 = ttk.Button(self, text="Back to Home",
                            command=lambda: controller.show_frame(StartPage))
        button1.pack()

        button2 = ttk.Button(self, text="Page One",
                            command=lambda: controller.show_frame(PageOne))
        button2.pack()


class PageThree(tk.Frame):

    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        label = tk.Label(self, text="Graph Page!", font=LARGE_FONT)
        label.pack(pady=10,padx=10)

        button1 = ttk.Button(self, text="Back to Home",
                            command=lambda: controller.show_frame(StartPage))
        button1.pack()

        f = Figure(figsize=(5,5), dpi=100)
        a = f.add_subplot(111)
        a.plot([1,2,3,4,5,6,7,8],[5,6,1,3,8,9,3,5])

        

        canvas = FigureCanvasTkAgg(f, self)
        canvas.show()
        canvas.get_tk_widget().pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)

        toolbar = NavigationToolbar2TkAgg(canvas, self)
        toolbar.update()
        canvas._tkcanvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        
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
        #   pass
        for x in range(windowSize-overlap,len(inputArray),windowSize-overlap):
            temp = convolve(inputArray[curX:x], hanning(self.windowSize))
            curX = x
            filtered.extend(temp)
        return filtered


# app = SeaofBTCapp()
# app.mainloop()
d1 = pp.dataset[[5]]
d1 = d1.reset_index(drop = True)
pp.scaler = MinMaxScaler()
d2 = pp.scaler.fit_transform(d1)
d3 = pp.bandpass_filter(d2,pp.BANDS[0][0],pp.BANDS[0][1],128,order =8)