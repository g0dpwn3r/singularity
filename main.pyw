import wx
from source import CompressFiles, DecompressFiles
from source.WindowMain import WindowMain


if __name__ == '__main__':
   app = wx.App()
   WindowMain(None, "Wizit singularity")
   app.MainLoop()