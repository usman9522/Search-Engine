def get_search_history(filename):
    data = []
    with open(filename, 'r') as file:
        for line in file:                                 #one time run
            data.append(line.rstrip('\n'))
    return data

def frequency(data):                   # this code is just reading and creating files
    dic = {}                           # first run this code, this will create files that will be use by second code
    for i in data:                     # then run the second code to search the query.
        if i in dic:
            dic[i] += 1
        else:
            dic[i] = 1

    return dic


def counting_sort(dic):
    maximum = max(dic.values())
    count = [0] * (maximum + 1)
    for value in dic.values():
        count[value] += 1
    sorted_items = []

    reverse = {}
    for key, value in dic.items():
        if value not in reverse:
            reverse[value] = []
        reverse[value].append(key)

    for value in range(maximum, -1, -1):
        if count[value] > 0:
            for key in reverse[value]:
                sorted_items.append((key, value))
    with open('top_50.txt','w') as file:
        for i in range(50):
            file.write(f'{sorted_items[i][0]}  ;;  {sorted_items[i][1]}  ;; {sorted_items[i][1]/9930936} \n')
    return sorted_items



def first_10000(sorted_items):
    temp = []
    for i in range(len(sorted_items)):
        temp.append(sorted_items[i][0])
    return temp[:10000]

def remaining(sorted_items):
    temp = []
    for i in range(len(sorted_items)):
        temp.append(sorted_items[i][0])
    return temp[10000:]

def url_10000(filename , arr):
    dic = {}
    with open(filename, 'r') as file:
        for line in file:
            a = line.rstrip('\n')
            b ,c= a.split(':')
            dic[b] = c
    arr = sorted(arr)
    with open('sorted_first_10000_urlssss.txt', 'w') as file:
        for i in arr:
            file.write(i + ':'+ dic[i] + '\n')


def remaining_urls(filename,arr):
    dic = {}
    with open(filename, 'r') as file:
        for line in file:
            a = line.rstrip('\n')
            b ,c= a.split(':')
            dic[b] = c
    arr = sorted(arr)
    with open('sorted_remaining_urlssss.txt', 'w') as file:
        for i in arr:
            file.write(i + ':'+ dic[i] + '\n')




def files_chunk(filename):
    files_name = []
    a = None
    with open(filename, 'r') as file:
        count = 0
        for line in file:
            x = line
            b  = line.rstrip().split(':')[0]
            c = b+'.txt'
            if count%1000 == 0:
                if a:
                    a.close()
                a = open(c,'w')
                files_name.append(b)
            a.write(x)
            count += 1
        if a:
            a.close()
    with open('files_name.txt', 'w') as file:
        for i in files_name:
            file.write(i+'\n')












def main():
    a = get_search_history('search-history.txt')
    b = frequency(a)
    c = counting_sort(b)
    f_10000 = first_10000(c)
    rem = remaining(c)
    url_10000('search-results.txt',f_10000)
    remaining_urls('search-results.txt',rem)
    files_chunk('sorted_remaining_urlssss.txt')

main()




