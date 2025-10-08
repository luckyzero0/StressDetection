import numpy as np
import matplotlib.pyplot as plt
from sklearn import svm, datasets


def make_meshgrid(x, y, h=.02):
    """Create a mesh of points to plot in

    Parameters
    ----------
    x: data to base x-axis meshgrid on
    y: data to base y-axis meshgrid on
    h: stepsize for meshgrid, optional

    Returns
    -------
    xx, yy : ndarray
    """
    x_min, x_max = x.min() - 1, x.max() + 1
    y_min, y_max = y.min() - 1, y.max() + 1
    xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
                         np.arange(y_min, y_max, h))
    return xx, yy


def plot_contours(ax, clf, xx, yy, **params):
    """Plot the decision boundaries for a classifier.

    Parameters
    ----------
    ax: matplotlib axes object
    clf: a classifier
    xx: meshgrid ndarray
    yy: meshgrid ndarray
    params: dictionary of params to pass to contourf, optional
    """
    Z = clf.predict(np.c_[xx.ravel(), yy.ravel()])
    Z = Z.reshape(xx.shape)
    out = ax.contourf(xx, yy, Z, **params)
    return out


# import some data to play with
iris = datasets.load_iris()
# Take the first two features. We could avoid this by using a two-dim dataset
X = iris.data[:, :2]
y = iris.target

# we create an instance of SVM and fit out data. We do not scale our
# data since we want to plot the support vectors
C = 1.0  # SVM regularization parameter

models = [svm.SVC(kernel='linear', C=C),
          svm.LinearSVC(C=C),
          svm.SVC(kernel='rbf', gamma=0.7, C=C),
          svm.SVC(kernel='poly', degree=3, C=C)]
models = (clf.fit(X, y) for clf in models)

# title for the plots
titles = ('SVC with linear kernel',
          'LinearSVC (linear kernel)',
          'SVC with RBF kernel',
          'SVC with polynomial (degree 3) kernel')

def main(inputModels = None, titles = None,X0 = None, X1 = None, Y = None,axisTitle = None):
    print(inputModels)
    # Set-up 2x2 grid for plotting.
    unique = list(set(Y))
    if (len(inputModels) == 1):
        fig, sub = plt.subplots(1, 1)  
        xx, yy = make_meshgrid(X0, X1)
        
        plot_contours(sub, inputModels[0], xx, yy,
                          cmap=plt.cm.coolwarm, alpha=0.8)
        sc = sub.scatter(X0, X1, c=Y, cmap=plt.cm.coolwarm, s=20, edgecolors='k')
        sub.set_xlim(xx.min(), xx.max())
        sub.set_ylim(yy.min(), yy.max())
        sub.set_xlabel(axisTitle[0])
        sub.set_ylabel(axisTitle[1])
        sub.set_xticks(())
        sub.set_yticks(())
        sub.set_title(titles[0])  
        # sub.legend(loc = "upper left")
        plt.colorbar(sc)
    else:
        fig, sub = plt.subplots(2, 2)
        plt.subplots_adjust(wspace=0.4, hspace=0.4)
        xx, yy = make_meshgrid(X0, X1)
        for clf, title, ax in zip(inputModels, titles, sub.flatten()):
            plot_contours(ax, clf, xx, yy,
                          cmap=plt.cm.coolwarm, alpha=0.8)
            ax.scatter(X0, X1, c=Y, cmap=plt.cm.coolwarm, s=20, edgecolors='k')
            ax.set_xlim(xx.min(), xx.max())
            ax.set_ylim(yy.min(), yy.max())
            ax.set_xlabel(axisTitle[0])
            ax.set_ylabel(axisTitle[1])
            ax.set_xticks(())
            ax.set_yticks(())
            ax.set_title(title)

    plt.show()

# if __name__ == '__main__':
    # main(inputModels = models, titles = titles, X0 = X[:,0], X1 = X[:,1], Y=y)

def logistPlot(model, X1,X2, Y,title,axisTitle):
    # Plot the decision boundary. For that, we will assign a color to each
    # point in the mesh [x_min, x_max]x[y_min, y_max].

    h = .02
    x_min, x_max = X1.min() - .5, X1.max() + .5
    y_min, y_max = X2.min() - .5, X2.max() + .5
    xx, yy = np.meshgrid(np.arange(x_min, x_max, h), np.arange(y_min, y_max, h))
    Z = model.predict(np.c_[xx.ravel(), yy.ravel()])
    # Put the result into a color plot
    Z = Z.reshape(xx.shape)
    plt.figure(1, figsize=(4, 3))
    plt.pcolormesh(xx, yy, Z, cmap=plt.cm.coolwarm)

    # Plot also the training points
    plt.scatter(X1, X2, c=Y, edgecolors='k', cmap=plt.cm.coolwarm)
    plt.xlabel(axisTitle[0])
    plt.ylabel(axisTitle[1])
    plt.title(title)
    plt.xlim(xx.min(), xx.max())
    plt.ylim(yy.min(), yy.max())
    plt.xticks(())
    plt.yticks(())

    plt.show()