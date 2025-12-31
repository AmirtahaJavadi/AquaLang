programs = [
    ("ok_1", """
    int x;
    int y;

    func add(int a, int b) {
        return a + b;
    }

    func main() {
        x = 10;
        y = 20;
        int result = add(x, y);
        if (result > 25) {
            print("Result is greater than 25");
        } else {
            print("Result is less than or equal to 25");
        }
        return 0;
    }
    """),
    ("ok_2", """
    float temp;
    func main() {
        float value = 2.5;
        temp = value;
        if (true && (value > 1.0)) {
            print("ok");
        }
        return 0;
    }
    """),
    ("syntax_error", """
    func main() {
        int 1x;
        return 0;
    }
    """),
    ("parser_error", """
    int x
    func main( {
        x = 1;
        return 0;
    }
    """),
    ("semantic_error", """
    int x;
    func main() {
        bool b;
        b = x;
        return 0;
    }
    """),
]