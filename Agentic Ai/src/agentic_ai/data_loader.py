from datasets import load_dataset

def load_incidents():
    dataset = load_dataset("6StringNinja/synthetic-servicenow-incidents", split="train")
    return dataset

if __name__ == "__main__":
    data = load_incidents()
    print(data[0])
    print("Total records:", len(data))
