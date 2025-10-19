# -*- coding: utf-8 -*-

import wx
from Inc import SerialHandler
from GUI import WindowMain

class WindowSerial(wx.Frame):
    UserId = ""
    serialInput = None

    def __init__(self, parent, title, userID):
        super(WindowSerial, self).__init__(parent, title=title, size=(350, 260))
        self.UserId = userID
        self.InitGUI()
        self.Center()
        self.Show()


    def InitGUI(self):
        panel = wx.Panel(self)
        titleText = wx.StaticText(panel, label="Please enter serial!", pos=(125, 15))
        serialLabel = wx.StaticText(panel, label="Enter serial", pos=(145, 50))
        self.serialInput = wx.TextCtrl(panel, pos=(45, 95), size=(250, 25))
        ConfirmButton = wx.Button(panel, pos=(100, 155), size=(150, 25), label="Confirm ")
        ConfirmButton.Bind(wx.EVT_BUTTON, self.serial)

    def serial(self, event):
        Sh = SerialHandler.SerialHandler(self.serialInput.GetValue(), self.UserId)
        if Sh.ret == True:
            Wm = WindowMain.WindowMain(None, "Compress")
            Wm.show()
            self.Close();
        else:
            print "Wrong serial input"
