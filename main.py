# This is a sample Python script.
from JDParser import parse_jd
# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.


def print_hi(name):
    # Use a breakpoint in the code line below to debug your script.
    print(f'Hi, {name}')  # Press Ctrl+F8 to toggle the breakpoint.


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    with open("MasterCV.json", 'r') as f:
        cv = f.read()
    with open("jd.txt", 'r') as f:
        jd=f.read()

    print(parse_jd(jd))
# See PyCharm help at https://www.jetbrains.com/help/pycharm/
