import time
class Node:
    def __init__(self, query, url):
        self.query = query
        self.url = url
        self.left = None
        self.right = None

class BST:
    def __init__(self):
        self.root = None

    def tree(self, sorted_list):
        self.root = self._tree(sorted_list, 0, len(sorted_list) - 1)


    def _tree(self, sorted_list, start, end):
        if start > end:
            return None
        mid = (start + end) // 2
        query, url = sorted_list[mid].split(':')
        node = Node(query.strip(), url.strip())

        node.left = self._tree(sorted_list, start, mid - 1)
        node.right = self._tree(sorted_list, mid + 1, end)
        return node

    def search(self, query):
        return self._search(self.root, query)

    def _search(self, node, query):
        if node is None:
            return None
        elif query == node.query:
            return node.url
        elif query < node.query:
            return self._search(node.left, query)
        else:
            return self._search(node.right, query)

    def search_in_files(self,query):
        files_name = []
        with open('files_name.txt', 'r') as file:
            for line in file:
                files_name.append(line.strip())
        for i in range(len(files_name)-1):
            if query >= files_name[i] and query < files_name[i+1]:
                name = files_name[i]+'.txt'
                with open(name, 'r') as file:
                    for line in file:
                        a , b = line.strip().split(':')
                        if a == query:
                            return b
            if query >= files_name[-1]:
                name = files_name[-1]+'.txt'
                with open(name, 'r') as file:
                    for line in file:
                        a , b = line.strip().split(':')
                        if a == query:
                            return b
        return None



def main():
    bst = BST()
    sorted_list = []
    with open('sorted_first_10000_urlssss.txt', 'r') as file:
        for line in file:
            line = line.strip()
            sorted_list.append(line)
    bst.tree(sorted_list)
    a = input('Please Enter the Search Query: ')
    start = time.time()
    res = bst.search(a)
    if res:
        print(f'Output: {res}')
        print('URLs Read From: Memory')
    else:
        rs = bst.search_in_files(a)
        if rs:
            print(f'Output: {rs}')
            print('URLs Read From: File')
        else:
            print('Query not Found')
    end = time.time()
    print(end-start)


main()


