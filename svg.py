class animal:
    def __init__(self, name):
        self.name = name

    def eat(self):
        return self.name + self.name


animal1 = animal("cow")
print(f"{animal1.name} is eating")
print("Nice!!")
print("Nice!!")
