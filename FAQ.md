# Sloplang FAQ

Comprehensive questions and answers about Sloplang syntax, semantics, and practical usage — derived from the official Sloplang book.

---

## Table of Contents

1. [Values and Types](#1-values-and-types)
2. [Variables and Assignment](#2-variables-and-assignment)
3. [Arithmetic and Operators](#3-arithmetic-and-operators)
4. [Booleans and Conditionals](#4-booleans-and-conditionals)
5. [Control Flow](#5-control-flow)
6. [Functions](#6-functions)
7. [Arrays](#7-arrays)
8. [Hashmaps](#8-hashmaps)
9. [Strings](#9-strings)
10. [Input and Output](#10-input-and-output)
11. [Error Handling](#11-error-handling)
12. [Data Structures](#12-data-structures)
13. [Algorithms and Patterns](#13-algorithms-and-patterns)
14. [Type Conversions and Casting](#14-type-conversions-and-casting)
15. [Scope and Globals](#15-scope-and-globals)
16. [Transpiler Behavior and Panics](#16-transpiler-behavior-and-panics)
17. [Limitations and Missing Features](#17-limitations-and-missing-features)

---

## 1. Values and Types

### Q: What is the fundamental data model in Sloplang?
**A:** Everything is an array. Numbers, strings, booleans, null — all stored as arrays. A number `42` must be written as `[42]`. A string `"hello"` is implicitly a single-element string array. There are no primitive scalar types.

### Q: What numeric types does Sloplang support?
**A:** Three: `int64` (e.g. `[42]`), `uint64` (e.g. `[42u]`), and `float64` (e.g. `[3.14]`). Scientific notation is supported for floats: `[1.79e308]`, `[5e-324]`.

### Q: Can I mix int64 and float64 in arithmetic?
**A:** No. Mixing numeric types panics at runtime. `[1] + [1.0]` panics. `[1u] + [1]` also panics. All operands in an expression must be the same numeric type.

### Q: How do I write a number literal?
**A:** Always inside brackets: `[42]`, `[3.14]`, `[-1]`, `[42u]`. Writing bare `42` outside brackets is a parse error.

### Q: How does null work?
**A:** Null must be written as `[null]`. Bare `null` outside brackets is a parse error. Null cannot participate in arithmetic, ordered comparisons, iteration, or boolean contexts — all of these panic. Use `== [null]` to test for null.

### Q: How do booleans work?
**A:** `true` produces `[1]` and `false` produces `[]` (empty array). They are not special types — `true == [1]` evaluates to `[1]`. Only `[1]` is truthy and only `[]` is falsy. Everything else panics in boolean context.

### Q: What happens if I write `[true]`?
**A:** It creates `[[1]]` — a nested array. `true` is already `[1]`, so wrapping it in brackets nests it. This is almost never what you want. Use `true` or `[1]` directly, never `[true]`.

### Q: Can arrays hold mixed types?
**A:** Arrays can syntactically hold mixed types (e.g. `[1, 3.14, "hello"]`), but type safety is enforced at runtime when you perform operations. Element-wise arithmetic requires all elements to be the same type.

### Q: What escape sequences are supported in strings?
**A:** Four: `\n` (newline), `\t` (tab), `\\` (literal backslash), `\"` (double quote).

---

## 2. Variables and Assignment

### Q: How do I declare and assign a variable?
**A:** Simply assign: `x = [42]`. There is no `let`, `var`, or `const` keyword. The first assignment declares the variable.

### Q: Can I reassign a variable to a different type?
**A:** Yes. Variables are dynamically typed. `x = [42]` then `x = "hello"` is valid.

### Q: What happens if I use a variable before assigning it?
**A:** The program panics with `"sloplang: variable used before assignment"`.

### Q: Is there destructuring / multi-assignment?
**A:** Yes. `a, b = some_expr` unpacks a two-element array into `a` and `b`. This is used for dual-return functions: `val, err = to_num("42")`.

### Q: Can I declare a constant?
**A:** No. Sloplang has no constant declarations. All variables are mutable.

---

## 3. Arithmetic and Operators

### Q: How does arithmetic work on arrays?
**A:** All arithmetic is element-wise. `[1, 2, 3] + [4, 5, 6]` gives `[5, 7, 9]`. Both arrays must be the same length and same element type, or it panics.

### Q: Is there broadcasting (e.g. adding a scalar to a vector)?
**A:** No. `[1, 2, 3] + [10]` panics because the lengths don't match. You must ensure both arrays are the same length.

### Q: What arithmetic operators are available?
**A:** `+` (add), `-` (subtract), `*` (multiply), `/` (integer division, truncates toward zero), `%` (modulo), `**` (power, right-associative), and unary `-` (negate).

### Q: What is the operator precedence?
**A:** From lowest to highest:
1. `||`
2. `&&`
3. `==`, `!=`, `<`, `>`, `<=`, `>=`
4. `+`, `-`, `++`, `--`, `??`, `~@`
5. `*`, `/`, `%`
6. `**` (right-associative)
7. Unary prefix: `-`, `!`, `#`, `~`, `>>`, `##`, `@@`
8. Function call
9. Postfix: `$`, `@`, `::`
10. Primary: literals, identifiers, `(expr)`

### Q: How do I negate a value twice (double negation)?
**A:** Write `-(-x)`. You cannot write `--x` because `--` is the TOKEN_REMOVE operator (removes first occurrence of a value from an array). The lexer greedily consumes `--` as a single token.

### Q: What happens with division by zero?
**A:** Panics with `"sloplang: division by zero"`. Similarly, modulo by zero panics with `"sloplang: modulo by zero"`.

### Q: Are there any integer overflow checks?
**A:** Yes. `MinInt64 / -1` panics with `"sloplang: integer overflow"`, and negating `MinInt64` panics with `"sloplang: cannot negate MinInt64"`.

### Q: Do comparison operators work on multi-element arrays?
**A:** `==` and `!=` do deep structural equality on arrays of any size. But `<`, `>`, `<=`, `>=` require single-element arrays and panic on multi-element inputs.

### Q: Do logical operators short-circuit?
**A:** No. Both operands of `&&` and `||` are always evaluated. If either has side effects (e.g. a function call that prints), both side effects occur.

---

## 4. Booleans and Conditionals

### Q: What values can I use as a boolean condition?
**A:** Only `[1]` (truthy) and `[]` (falsy). Everything else — `[0]`, strings, floats, null, multi-element arrays — panics in boolean context.

### Q: Why does `if [0] { ... }` panic?
**A:** Because `[0]` is not a valid boolean. Sloplang enforces strict truthiness. Use `[]` for false and `[1]` for true. To test if a number is zero, compare explicitly: `if x == [0] { ... }`.

### Q: How do I check if a string is non-empty?
**A:** Compare explicitly: `if s != "" { ... }`. Do not use `if s { ... }` — that panics.

### Q: How do I check if a float is non-zero?
**A:** Compare explicitly: `if f != [0.0] { ... }`. Floats panic in boolean context.

### Q: Can I use `[0]` as false?
**A:** No. `[0]` panics in boolean context. Use `[]` (empty array) or `false` for false.

---

## 5. Control Flow

### Q: Is there an `else if` keyword?
**A:** No. Chain conditions by nesting `if` inside `else`:
```
if x > [10] {
    |> "big\n"
} else {
    if x > [5] {
        |> "medium\n"
    } else {
        |> "small\n"
    }
}
```

### Q: Is there a `while` loop?
**A:** No. Use `for { if condition { break } ... }` (infinite loop with break):
```
i = [0]
for {
    if i >= [10] { break }
    i = i + [1]
}
```

### Q: How does `for-in` iteration work?
**A:** `for item in arr { ... }` iterates over each element. For numeric arrays, `item` is wrapped as a single-element array (e.g. `[10]`, `[20]`). For string arrays, `item` is the raw string.

### Q: Does `for-in` give me an index?
**A:** No. You must track the index manually:
```
i = [0]
for item in arr {
    // use i as the index
    i = i + [1]
}
```

### Q: How do I iterate with an index using dynamic access?
**A:** Use an infinite loop with `$`:
```
i = [0]
n = #arr
for {
    if i >= n { break }
    val = arr$i
    i = i + [1]
}
```

### Q: Is there a `continue` statement?
**A:** No. Sloplang only has `break`. To skip an iteration, use an `if` guard around the body logic.

### Q: Is there a `switch`/`match` statement?
**A:** No. Use nested `if`/`else` chains.

### Q: Is there block-level scoping?
**A:** No. All variables within a function share a single flat scope. A variable set inside a loop or `if` block is visible throughout the entire function.

### Q: Is there variable shadowing within blocks?
**A:** No. Shadowing is not permitted within a function — you cannot redeclare a name in an inner block. However, function parameters shadow globals with the same name.

---

## 6. Functions

### Q: How do I declare a function?
**A:** Use `fn` at the top level:
```
fn add(a, b) {
    <- a + b
}
```

### Q: How do I return a value from a function?
**A:** Use `<-`:
```
fn double(x) {
    <- x * [2]
}
```

### Q: Can I have multiple return statements?
**A:** Yes. Early return is idiomatic:
```
fn sign(x) {
    if x > [0] { <- [1] }
    if x < [0] { <- -[1] }
    <- [0]
}
```

### Q: What happens if a function doesn't have a `<-` on every code path?
**A:** It fails to compile.

### Q: Can I use `<-` outside a function?
**A:** No. It's a compile error.

### Q: Can I nest function declarations?
**A:** No. Functions must be declared at the top level, outside any other function.

### Q: Can I store a function in a variable or pass it as an argument?
**A:** No. Functions are not first-class values. They can only be declared at top level and called by name.

### Q: How do I simulate higher-order functions / callbacks?
**A:** Use a string-based dispatcher:
```
fn do_add(a, b) { <- a + b }
fn do_mul(a, b) { <- a * b }

fn apply_op(op, a, b) {
    if op == "add" { <- do_add(a, b) }
    if op == "mul" { <- do_mul(a, b) }
    <- []
}
```

### Q: Does Sloplang have closures or lambdas?
**A:** No. There are no closures, lambdas, or anonymous functions.

### Q: Is there tail-call optimization?
**A:** No. Deep recursion will overflow the stack. Use recursion only for naturally bounded depth.

### Q: How do I return multiple values from a function?
**A:** Return a multi-element array and unpack at the call site:
```
fn divmod(x, y) {
    <- [x / y, x % y]
}
q, r = divmod([7], [3])
```

### Q: Is there function overloading?
**A:** No. Each function name must be unique.

### Q: Are there default parameter values?
**A:** No. All parameters are required.

### Q: Are there variadic functions (variable number of arguments)?
**A:** No. Pass an array if you need variable-length input.

---

## 7. Arrays

### Q: How do I create an array?
**A:** Array literals: `[1, 2, 3]`, `[]` (empty), `[[1, 2], [3, 4]]` (nested).

### Q: How do I access an element by index?
**A:** Two ways:
- Literal index: `arr@0` (compile-time constant)
- Dynamic index: `arr$i` (variable)

### Q: How do I set an element at an index?
**A:** `arr@0 = [99]` (literal) or `arr$i = [99]` (dynamic).

### Q: How do I push to an array?
**A:** `arr << [val]` — spreads elements. `arr << [3, 4]` adds 3 and 4 separately.

### Q: How do I push a sub-array as a single nested element?
**A:** `arr <<< [3, 4]` — nests the entire right side as one element, producing `[..., [3, 4]]`.

### Q: How do I pop the last element?
**A:** `last = >>arr` — prefix pop, mutates `arr` in place, returns the removed element.

### Q: How do I remove an element at a specific index?
**A:** `removed = arr ~@ [1]` — removes element at index 1, returns it, mutates `arr`. For hashmaps, use a string operand to remove a key: `removed = map ~@ "key"`.

### Q: How do I get the length of an array?
**A:** `#arr` returns the length as `[n]` (single-element array).

### Q: Can I use `#arr` inside a slice expression?
**A:** No. `arr::0::#arr` is a parse error. Store the length first:
```
len = #arr
result = arr::0::len
```

### Q: How do I slice an array?
**A:** `arr::start::end` — half-open range `[start, end)`. Returns a new array without modifying the original.

### Q: How do I concatenate two arrays?
**A:** `a ++ b` — returns a new array with all elements from both. Neither source is modified.

### Q: How do I remove the first occurrence of a value?
**A:** `arr -- [val]` — returns a new array with the first occurrence removed. Does not mutate.

### Q: How do I deduplicate an array?
**A:** `~arr` — prefix unique. Returns a new array with duplicates removed, keeping first occurrences.

### Q: How do I check if an array contains a value?
**A:** `arr ?? [val]` — returns `[1]` if found, `[]` if not. The right operand must be single-element.

### Q: Does extracting a nested array create a copy?
**A:** No. It's a reference (pointer sharing). Mutating the extracted value also mutates the original:
```
matrix = [[1, 2], [3, 4]]
row = matrix@0
row << [99]
// matrix@0 is now [1, 2, 99]
```

### Q: Is there a built-in clone/deep-copy operation?
**A:** No. You must reconstruct the array manually.

### Q: How do I implement filter, map, and reduce?
**A:** Using loops:
```
// Filter
result = []
for item in arr {
    if item > [0] { result << item }
}

// Map (double each)
result = []
for item in arr {
    result << item * [2]
}

// Reduce (sum)
acc = [0]
for item in arr {
    acc = acc + item
}
```

### Q: Is there a built-in sort?
**A:** No. You must implement sorting yourself (see Chapter 10 for examples of bubble, merge, quick, and heap sort).

### Q: How do I swap two elements in an array?
**A:** Three-variable swap:
```
tmp = arr$a
arr$a = arr$b
arr$b = tmp
```

### Q: Is there an `++i` or `i++` increment shorthand?
**A:** No. Always write `i = i + [1]`.

---

## 8. Hashmaps

### Q: How do I declare a hashmap?
**A:** With keys in braces:
```
person{name, age} = ["alice", [30]]
```
Empty hashmap: `counts{} = []`

### Q: How do I read a hashmap key?
**A:** Literal: `person@name`. Dynamic: `person$k` where `k` is a string variable.

### Q: How do I write/update a hashmap key?
**A:** `person@name = "bob"` or `person$k = "bob"`. Assigning to a non-existent key adds it.

### Q: How do I get all keys of a hashmap?
**A:** `##map` returns an array of key strings in insertion order.

### Q: How do I get all values of a hashmap?
**A:** `@@map` returns an array of values in insertion order.

### Q: How do I check if a key exists?
**A:** `##map ?? "keyname"` — returns `[1]` if key exists, `[]` if not.

### Q: How do I iterate over a hashmap?
**A:**
```
for k in ##map {
    val = map$k
    |> k
    |> ": "
    |> str(val)
    |> "\n"
}
```

### Q: Can I delete a key from a hashmap?
**A:** Yes. Use `~@` with a string operand: `removed_val = map ~@ "keyname"`. This removes the key and returns its value, mutating the hashmap in place.

### Q: Can I nest hashmaps?
**A:** Yes, but not with nested literal syntax. Create each hashmap separately:
```
inner{val} = [[42]]
outer{data} = [inner]
```

### Q: Does hashmap equality depend on insertion order?
**A:** Yes. Two hashmaps with the same keys and values but different insertion orders are not equal with `==`.

### Q: Can I use a hashmap as a set?
**A:** Yes. Use keys as set members with a dummy value:
```
set{} = []
set@apple = [1]
if ##set ?? "apple" { ... }
```

### Q: Can I access hashmap values by numeric index?
**A:** Yes. `map$i` where `i` is an int64 accesses by insertion-order index (0 = first key, 1 = second key, etc.).

---

## 9. Strings

### Q: How do I concatenate strings?
**A:** You cannot concatenate strings with an operator. `++` is array concat, not string join. `"a" ++ "b"` produces `["a", "b"]`, not `"ab"`. Use multiple `|>` calls for output, or `.>>`/`.>` for file output:
```
|> "hello"
|> " "
|> "world"
```

### Q: How do I build a string from parts?
**A:** There is no string builder or string concatenation operator. For output, use sequential `|>` calls. For file output, use sequential `.>>` calls. In case two strings are required to be concated, add them to a file in the way you want and re-read them.

### Q: How do I split a string?
**A:** `split(str, sep)`:
```
words = split("hello world", " ")  // ["hello", "world"]
```

### Q: Can I split a string into individual characters?
**A:** Yes, use `to_chars(str)`:
```
chars = to_chars("hello")  // ["h", "e", "l", "l", "o"]
```
Note: `split(str, "")` does NOT work for this — it returns the original string unchanged.

### Q: How do I get the length of a string?
**A:** There is no direct string-length function. You can split into characters with `to_chars()` and then use `#`:
```
len = #to_chars("hello")  // [5]
```

### Q: How do I access a specific character in a string?
**A:** Split into characters first with `to_chars()`, then index:
```
chars = to_chars("hello")
first = chars@0  // "h"
```

### Q: Can I compare strings?
**A:** Yes. `==` and `!=` work for string equality. `<`, `>`, `<=`, `>=` also work for lexicographic comparison on single-element string arrays.

### Q: How do I convert a number to a string?
**A:** `str([42])` produces `"[42]"` (with brackets). There is no built-in way to produce `"42"` without brackets. Use `fmt_float()` for formatted numeric output: `fmt_float([42], [0])` produces `"42"`.

### Q: How do I parse a string to a number?
**A:** `val, err = to_num("42")`. Returns int64 for integer strings, float64 for decimal strings. Returns `([], [1])` on failure.

---

## 10. Input and Output

### Q: How do I print to stdout?
**A:** `|> expr`. No trailing newline — you must add `"\n"` yourself:
```
|> "hello\n"
```

### Q: How do I print a number?
**A:** Convert to string first: `|> str([42])` prints `[42]`. You cannot print a number directly without `str()`.

### Q: How do I print multiple values on the same line?
**A:** Use sequential `|>` calls:
```
|> "value: "
|> str(x)
|> "\n"
```

### Q: How do I read a line from stdin?
**A:** `line, err = <|`. Returns `(line_string, [0])` on success, `("", [1])` on EOF/error.

### Q: How do I read all lines from stdin until EOF?
**A:**
```
line, err = <|
for {
    if err != [0] { break }
    // process line
    line, err = <|
}
```

### Q: How do I read a file?
**A:** `data, err = <. "filename.txt"`. Returns `(contents, [0])` on success, `("", [1])` on error.

### Q: How do I write to a file?
**A:** `.> "out.txt" data` (truncate/create). `.>> "out.txt" data` (append/create).

### Q: Can I catch file write errors?
**A:** No. `.>` and `.>>` panic on error. There is no dual-return for writes.

### Q: How do I write a number to a file without brackets?
**A:** `str([42])` produces `"[42]"`. There is no built-in bracket-free format. Workaround: use `fmt_float([42], [0])` which produces `"42"`, or keep values as strings throughout.

### Q: Is output buffered?
**A:** No. All I/O is unbuffered and immediate.

### Q: How do I read command-line arguments?
**A:** You can't. There is no built-in way to access command-line arguments — no `os.Args` equivalent exists. The `slop` CLI takes a source file but does not pass remaining arguments to the running program. Read input from stdin (`<|`) or from a known file path (`<. "input.txt"`) instead.

---

## 11. Error Handling

### Q: How does error handling work?
**A:** Dual-return pattern: functions that can fail return `[result, errcode]`. Error code `[0]` means success; nonzero means failure:
```
fn safe_div(a, b) {
    if b == [0] { <- [[], [1]] }
    <- [a / b, [0]]
}
result, err = safe_div([10], [3])
if err == [0] { ... }
```

### Q: Is there try/catch/exceptions?
**A:** No. Sloplang has no exception mechanism. Runtime panics terminate the program immediately with no recovery.

### Q: How do I propagate errors?
**A:** Check the error code and return it upward:
```
fn wrapper(x) {
    val, err = some_fallible(x)
    if err != [0] { <- [[], err] }
    <- [val * [2], [0]]
}
```

### Q: What built-in operations use dual-return?
**A:** `<|` (read stdin), `<. "path"` (read file), and `to_num(str)` (parse number).

### Q: What built-in operations panic on error instead?
**A:** `.>` (write file), `.>>` (append file), division by zero, modulo by zero, index out of bounds, type mismatches, boolean coercion, and null operations.

### Q: How do I terminate the program with an error code?
**A:** `exit([1])` — terminates immediately. `[0]` means success by POSIX convention.

### Q: Can I use the error code directly as a boolean?
**A:** No! `if err { ... }` panics because `[0]` is not a valid boolean. Always compare: `if err != [0] { ... }`.

### Q: Is there a stack trace on panic?
**A:** No user-visible stack trace from Sloplang. The Go runtime prints a goroutine trace to stderr, but there's no Sloplang-level stack trace.

---

## 12. Data Structures

### Q: How do I implement a stack?
**A:** Use an array with `<<` (push) and `>>` (pop):
```
stack = []
stack << [10]
top = >>stack
```

### Q: How do I implement a queue?
**A:** Use an array with `<<` (enqueue to back) and `~@ [0]` (dequeue from front):
```
queue = []
queue << [10]
front = queue ~@ [0]
```

### Q: How do I implement a priority queue / min-heap?
**A:** Use a parallel-array approach. Store elements in an array and implement sift-up/sift-down manually using index arithmetic (`parent = (i - [1]) / [2]`, `left = i * [2] + [1]`, `right = i * [2] + [2]`). There is no built-in heap.

### Q: How do I implement a tree (BST, red-black tree, B-tree)?
**A:** Use parallel arrays. There are no pointers or struct types. Store values, left-child indices, and right-child indices in separate arrays. Use `-[1]` as the null sentinel (no child):
```
vals = []
lefts = []
rights = []
```

### Q: How do I implement a graph?
**A:** Use an adjacency list with a hashmap:
```
graph{} = []
graph@a = ["b", "c"]
graph@b = ["d"]
```
Or use parallel arrays for numeric node IDs.

### Q: How do I implement a set?
**A:** Use a hashmap with dummy values:
```
visited{} = []
visited$node = [1]
if ##visited ?? node { ... }
```

### Q: How do I implement a linked list?
**A:** Use parallel arrays for `value` and `next` index. Use `-[1]` as null pointer sentinel. Linked lists are rarely needed — arrays with `<<` and `~@` cover most use cases.

### Q: Can I create struct-like objects?
**A:** Yes, use hashmaps:
```
node{val, left, right, color} = [[42], [-1], [-1], [0]]
```

### Q: Can I have an array of hashmaps?
**A:** Yes. Create hashmaps individually, then push them into an array with `<<<` (nested push, not `<<` which would spread):
```
nodes = []
node{val, left} = [[1], [-1]]
nodes <<< node
```

### Q: Is there a way to deep-copy a data structure?
**A:** No built-in clone. You must manually reconstruct. For simple arrays, you can use slicing: `copy = arr::0::len` creates a new array (but nested elements still share references).

---

## 13. Algorithms and Patterns

### Q: How do I implement a swap?
**A:** Three-variable swap (no destructuring):
```
tmp = arr$a
arr$a = arr$b
arr$b = tmp
```

### Q: How do I implement a `while` loop with a counter?
**A:**
```
i = [0]
for {
    if i >= [10] { break }
    // body
    i = i + [1]
}
```

### Q: How do I implement a nested loop (e.g. 2D iteration)?
**A:**
```
i = [0]
for {
    if i >= rows { break }
    j = [0]
    for {
        if j >= cols { break }
        // body using i, j
        j = j + [1]
    }
    i = i + [1]
}
```

### Q: How do I implement binary search?
**A:**
```
fn binary_search(arr, target) {
    lo = [0]
    hi = #arr - [1]
    for {
        if lo > hi { break }
        mid = (lo + hi) / [2]
        val = arr$mid
        if val == target { <- [mid, [0]] }
        if val < target {
            lo = mid + [1]
        } else {
            hi = mid - [1]
        }
    }
    <- [[-1], [1]]
}
```

### Q: How do I do BFS on a graph?
**A:** Use a queue (array with `~@ [0]` dequeue) and a visited set (hashmap):
```
queue = [start]
visited{} = []
for {
    if #queue == [0] { break }
    node = queue ~@ [0]
    if ##visited ?? node { } else {
        visited$node = [1]
        neighbors = graph$node
        for n in neighbors { queue << n }
    }
}
```

### Q: How do I do DFS on a graph?
**A:** Same as BFS but use a stack (`>>` pop from back) instead of a queue (`~@ [0]` dequeue from front).

### Q: How do I handle floating-point arithmetic?
**A:** All float operands must be float64. Use `[0.0]` instead of `[0]` when working with floats. Use `to_float()` to convert integers to floats. Use `fmt_float(val, decimals)` for precise output formatting.

### Q: How do I compute absolute value?
**A:** No built-in. Implement manually:
```
fn abs(x) {
    if x < [0] { <- -x }
    <- x
}
```

### Q: How do I compute min/max of two values?
**A:** No built-in. Implement manually:
```
fn min(a, b) {
    if a < b { <- a }
    <- b
}
fn max(a, b) {
    if a > b { <- a }
    <- b
}
```

### Q: How do I compute square root?
**A:** No built-in. Use Newton's method or similar numerical approach with float64 arithmetic. For A* pathfinding, approximate with `x ** [0.5]` (float exponentiation).

### Q: How do I represent infinity?
**A:** No built-in infinity constant. Use a very large number like `[999999999]` or `[1.79e308]` as a sentinel.

---

## 14. Type Conversions and Casting

### Q: How do I convert between int64 and float64?
**A:** Use `to_int()` and `to_float()`:
```
f = to_float([42])    // [42] as float64
i = to_int([3.14])    // [3] (truncates toward zero)
```

### Q: How do I convert a string to a number?
**A:** `val, err = to_num("42")`. It tries int64 first, then float64. Returns `([], [1])` on failure.

### Q: How do I convert a number to a string?
**A:** `str([42])` gives `"[42]"` (with brackets). For bracket-free output, use `fmt_float([42], [0])` which gives `"42"`.

### Q: How do I format a float with specific decimal places?
**A:** `fmt_float([3.14159], [2])` gives `"3.14"`.

### Q: How do I split a string into characters?
**A:** Use `to_chars("hello")` which returns `["h", "e", "l", "l", "o"]`.

### Q: Is there implicit type coercion?
**A:** No. Sloplang has no implicit casting whatsoever. All type conversions must be explicit.

---

## 15. Scope and Globals

### Q: How does variable scope work?
**A:** Top-level assignments create global variables. All functions can read and write globals. Within a function, all variables share a single flat scope (no block scoping).

### Q: Can a function modify a global variable?
**A:** Yes. Functions can directly read and write global variables:
```
counter = [0]
fn increment() {
    counter = counter + [1]
}
```

### Q: Do function parameters shadow globals?
**A:** Yes. A parameter name shadows a global with the same name within that function.

### Q: Can I declare a variable inside a loop and use it outside?
**A:** Yes. There is no block scoping. A variable set inside a loop or `if` block is visible throughout the entire function.

### Q: Can two functions share state?
**A:** Yes, through global variables. Since functions can read/write globals, multiple functions can share state via top-level variables.

---

## 16. Transpiler Behavior and Panics

### Q: How does Sloplang execute code?
**A:** It transpiles `.slop` → Go source → native binary, then runs the binary. It's not an interpreter.

### Q: What Go keywords conflict with Sloplang variable names?
**A:** If you name a variable `func`, `var`, `return`, `range`, `map`, etc., the transpiler automatically prefixes it with `slop_` in the generated Go. This is transparent — you don't see the conflict.

### Q: What are all the keywords reserved by Sloplang?
**A:** `true`, `false`, `fn`, `if`, `else`, `for`, `in`, `break`, `null`. These cannot be used as variable or function names.

### Q: What runtime panics can occur?
**A:**
- Division/modulo by zero
- Integer overflow (MinInt64 / -1, negate MinInt64)
- Index out of bounds
- Type mismatch in arithmetic (int64 vs float64, etc.)
- Array length mismatch in element-wise operations
- Invalid boolean (`[0]`, strings, floats, null, multi-element arrays)
- Null in arithmetic, comparisons, iteration
- Variable used before assignment
- File write errors (`.>`, `.>>`)
- Unterminated string literal

### Q: Can I catch panics?
**A:** No. There is no recovery mechanism in Sloplang.

---

## 17. Limitations and Missing Features

### Q: Is there string concatenation?
**A:** No operator for it. `++` is array concat. Use sequential `|>` for output, or write parts to a file with `.>>`.

### Q: Is there network I/O (HTTP, sockets)?
**A:** No. Write to a file and use an external tool.

### Q: Is there concurrency / async?
**A:** No. Sloplang is strictly sequential.

### Q: Are there classes, objects, or inheritance?
**A:** No. Use hashmaps as struct-like records.

### Q: Are there modules or imports?
**A:** No. Each `.slop` file is self-contained.

### Q: Is there a standard library?
**A:** No. Only the 8 built-in functions: `str()`, `split()`, `to_num()`, `exit()`, `to_chars()`, `to_int()`, `to_float()`, `fmt_float()`.

### Q: Is there regex support?
**A:** No.

### Q: Is there a random number generator?
**A:** No.

### Q: Can I do bitwise operations?
**A:** No. There are no bitwise AND, OR, XOR, or shift operators.

### Q: Can I format numbers without brackets for file output?
**A:** Use `fmt_float(val, decimals)`. For integers, `fmt_float([42], [0])` produces `"42"`.

### Q: Is there a `typeof` or type-checking function?
**A:** No. You cannot inspect the runtime type of a value.

### Q: Can I create multi-dimensional arrays with dynamic dimensions?
**A:** Yes, but manually. Use nested arrays and `<<<` to push sub-arrays:
```
matrix = []
row = [1, 2, 3]
matrix <<< row
```

### Q: Is there exception handling for index-out-of-bounds?
**A:** No. Always check bounds manually before indexing:
```
if idx >= [0] && idx < #arr {
    val = arr$idx
}
```

### Q: Can I read environment variables?
**A:** No.

### Q: Is there a way to measure execution time?
**A:** No. There are no timing primitives.

### Q: Can I define custom operators?
**A:** No. The operator set is fixed.

### Q: Is there `do-while` loop behavior?
**A:** Use `for { ... if condition { break } }` with the break at the end of the body instead of the beginning:
```
for {
    // body executes at least once
    if done_condition { break }
}
```

### Q: How do I handle the case where `to_num` returns int64 but I need float64?
**A:** Parse first, then convert:
```
val, err = to_num(s)
if err == [0] {
    val = to_float(val)
}
```

### Q: Can I write multi-line strings?
**A:** No. String literals cannot span multiple lines. Use `\n` for newlines within a string.

### Q: How do I represent a 2D grid for pathfinding?
**A:** Use a 1D array with manual row/column indexing:
```
// grid[row][col] => grid_arr$(row * cols + col)
idx = row * cols + col
val = grid$idx
```
Or use nested arrays (array of rows) with `<<<` and double indexing via `matrix$row` then `row_arr$col`.
