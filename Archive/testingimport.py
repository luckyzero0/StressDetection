import os
import glob




path = 'C:\\Users\\weiji\\Desktop\\fyp'
os.chdir(path)


extension = 'csv'

result = [i for i in glob.glob('*.{}'.format(extension))]
print(result)