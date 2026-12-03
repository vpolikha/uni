from typing import Dict, Tuple, List
import heapq


class Huffman:
    def __index(self, text: str) -> Dict[str, int]:
        res: Dict[str, int] = {}
        for c in text:
            res[c] = res.get(c, 0) + 1
        return res

    def __freq(self, index: Dict[str, int]) -> List[Tuple[int, str]]:
        res: List[Tuple[int, str]] = []
        heapq.heapify(res)
        for c, v in index.items():
            heapq.heappush(res, (v, c))
        return res

    def __extract_rows(self, tree: str) -> List[str]:
        if tree == "":
            return []
        rows = []
        end_len = 1
        cur_len = 1
        tree_len = len(tree)
        i = 0
        j = 1
        # print(tree)
        # while end_len <= tree_len:
        while True:
            # print("----------")
            cur_row = tree[i:j]
            # print("cur_row:", cur_row)
            rows.append(cur_row)
            ones = cur_row.count("1")
            # print("ones:", ones)
            shift = (cur_len - ones) * 2
            if shift == 0:
                break
            # print("shift:", shift)
            i = j
            j += shift
            end_len += shift
            cur_len = shift
        # print(rows)
        return rows

    def __normalise(self, rows: List[str]) -> List[str]:
        # print("rows:", rows)
        if rows == []:
            return []
        qrows: List[List[str]] = [["?"]]
        nrows: List[str] = ["0"]
        for i in range(0, len(rows) - 1):
            next_row = ["?" for _ in range(0, pow(2, i + 1))]
            k = 0
            for j in range(0, len(qrows[i])):
                if qrows[i][j] == "0" or rows[i][k] == "1":
                    next_row[j * 2] = "0"
                    next_row[j * 2 + 1] = "0"
                if qrows[i][j] == "?":
                    k += 1
            qrows.append(next_row)
        for i in range(1, len(qrows)):
            # print("-----")
            nrow = ""
            j = 0
            # print("cur_qrow:", "".join(qrows[i]))
            # print("cur_row:", rows[i])
            for e in qrows[i]:
                if e == "?":
                    nrow += rows[i][j]
                    j += 1
                else:
                    nrow += "0"
            # print("cur_nrow:", nrow)
            nrows.append(nrow)
        return nrows

    def __get_codes(self, rows: List[str], chars: List[str], rev: bool = False) -> Dict[str, str]:
        res: Dict[str, str] = {}
        codes: List[str] = []
        for r in range(0, len(rows)):
            for c in range(0, len(rows[r])):
                if rows[r][c] == "1":
                    binar = str(bin(c)[2:])
                    # print(binar)
                    codes.append("0" * (r - len(binar)) + binar)
        codes.reverse()
        for i in range(0, len(codes)):
            if rev:
                res[codes[i]] = chars[i]
            else:
                res[chars[i]] = codes[i]
        return res

    def encode(self, text: str) -> List[str]:
        res_tree = ""
        res_code = ""
        index = self.__index(text)
        if index == {}:
            return [res_tree, res_code]
        freq = self.__freq(index)
        chars = list(index.keys())
        # print("index:", index)
        # print("freq:", freq)
        while True:
            # print("---")
            min_a = heapq.heappop(freq)
            # print("min_a:", min_a)
            if len(freq) == 0:
                res_tree = "0" + res_tree
                break
            min_b = heapq.heappop(freq)
            # print("min_b:", min_b)
            heapq.heappush(freq, (min_a[0] + min_b[0], min_a[1] + min_b[1]))
            if len(min_b[1]) == 1:
                res_tree = "1" + res_tree
            else:
                res_tree = "0" + res_tree
            if len(min_a[1]) == 1:
                res_tree = "1" + res_tree
            else:
                res_tree = "0" + res_tree
            # print("res_tree:", res_tree)
        rows = self.__extract_rows(res_tree)
        # print("rows:", rows)
        nrows = self.__normalise(rows)
        # print("nrows:", nrows)
        dictionary = self.__get_codes(nrows, chars)
        # print("dictionary", dictionary)
        for c in text:
            res_code += dictionary[c]
        for c in chars:
            # print(c, " = ", str(bin(ord(c)))[2:])
            res_tree += format(ord(c), "07b")
            # res_tree += c
        return [res_tree, res_code]

    def __extract_chars(self, tree: str, rows: List[str]) -> List[str]:
        res: List[str] = []
        tree_len = 0
        for row in rows:
            tree_len += len(row)
        incr = 7
        # print(tree[tree_len:])
        for j in range(tree_len, len(tree), incr):
            # print(tree[j:j+incr])
            char = chr(int(tree[j:j + incr], 2))
            res.append(char)
        return res

    def __use_dict(self, bits: str, dictionary: dict[str, str]) -> str:
        result = ""
        current = ""

        for bit in bits:
            current += bit

            if current in dictionary:
                result += dictionary[current]
                current = ""

        return result

    def decode(self, tree: str, bits: str) -> str:
        res = ""
        rows = self.__extract_rows(tree)
        # print("rows:", rows)
        chars = self.__extract_chars(tree, rows)
        # print("chars:", chars)
        nrows = self.__normalise(rows)
        # print("nrows:", nrows)
        dictionary = self.__get_codes(nrows, chars, rev=True)
        # print("dictionary", dictionary)
        res = self.__use_dict(bits, dictionary)
        return res


str1 = "abcbacca"
str2 = "aabbddeeffjjccc"
str3 = "Polytechnic University of Armenia"
used = str3
huff = Huffman()
eres = huff.encode(used)
print(eres)
dres = huff.decode(eres[0], eres[1])
print(dres)
if dres == used:
    print("SUCCESS")
