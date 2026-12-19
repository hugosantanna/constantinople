"""A produce stand at the grocer's bay on the Mese.

The table and its stock all use the district prop library. The table leaves
the arcade open behind the stall. Coordinates below run from
the customer towards the shop and then across the table to the visitor’s right.
"""
from math import atan2,degrees
from street import streetFrame
from stonework import inspection,stop
from wares import Shop

def stock(book):
    frame=streetFrame(None).sub(-29.358,5.739,.002,90.)
    booth=Shop(book,'Head',frame.pt(0,0,0),frame.a)
    top=booth.add('Board','TrestleTable',1.39,0.,yaw=90.)
    jug=booth.add('Jug','Jug',1.24,0.,top,-15.)
    booth.add('Cup','Cup',1.31,.316,top,8.)
    booth.add('Bowl','Bowl',1.55,.553,top,32.)
    booth.add('Fruit','Melon',1.347,-.53,top,3.)
    booth.add('Ripe','Melon',1.572,-.242,top,81.)
    booth.add('Small','Bowl',1.243,.735,top,5.)
    booth.add('Sack','Sack',1.198,-1.286,0.,22.)
    booth.add('Basket','Basket_Round',1.468,1.321,0.,-14.)
    pitch=degrees(atan2((top+jug)*.5-1.70,1.24))
    customer=stop('Grocer',*frame.pt(0.,0.,0.),pitch,frame.a,2.1)
    for route in ('MarketDay','MarketShoulder'):
        inspection(route,[customer,stop('_Away',*streetFrame(None).pt(-82.,1.,-.025),3.,frame.a)])
    inspection('Grocer',[
        stop('Pavement',*frame.pt(-1.978,.294,-.027),-12.,frame.a-6.,2.414),
        customer,
        stop('Sack',*frame.pt(.0,0.,0.),-38.,frame.a-46.,1.99),
        stop('AfterDark',*frame.pt(-1.627,-.991,-.027),-12.,frame.a+18.,2.8,True,True)])
