from forward import D,run,tasks
if __name__=='__main__':
 for phase in ['pilot','screen','fine','gen','check','extra','anchor','audit','height','angle']:
    run(list(tasks(phase)),D/'02-rcwa'/(phase+'.csv'),4)

