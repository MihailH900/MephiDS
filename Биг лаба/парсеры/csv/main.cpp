#include <bits/stdc++.h>
using namespace std;

static inline string ltrim(string s) {
    s.erase(s.begin(), find_if(s.begin(), s.end(), [](unsigned char ch){ return !isspace(ch); }));
    return s;
}
static inline string rtrim(string s) {
    s.erase(find_if(s.rbegin(), s.rend(), [](unsigned char ch){ return !isspace(ch); }).base(), s.end());
    return s;
}
static inline string trim(string s) { return rtrim(ltrim(std::move(s))); }

static inline string to_lower(string s){ transform(s.begin(), s.end(), s.begin(), [](unsigned char c){return (char)tolower(c);}); return s; }
static inline string to_upper(string s){ transform(s.begin(), s.end(), s.begin(), [](unsigned char c){return (char)toupper(c);}); return s; }

static string title_case(const string &in) {
    string s = in;
    bool newWord = true;
    for (size_t i = 0; i < s.size(); ++i) {
        unsigned char c = s[i];
        if (isspace(c) || c=='-') {
            newWord = true;
        } else {
            if (newWord) { s[i] = (char)toupper(c); }
            newWord = false;
        }
    }
    return s;
}

static string digits_only(const string& s){
    string t; t.reserve(s.size());
    for(char c: s) { if (isdigit((unsigned char)c)) { t.push_back(c); } }
    return t;
}

static bool to_int(const string& s, int& out) {
    if (s.empty()) return false;
    try {
        size_t pos=0; long long v = stoll(s, &pos, 10);
        if (pos != s.size()) { return false; }
        out = (int)v;
        return true;
    } catch(...) { return false; }
}

static vector<string> split_csv_line(const string& line, char sep) {
    vector<string> fields;
    string cur;
    bool inQuotes = false;
    for (size_t i = 0; i < line.size(); ++i) {
        char c = line[i];
        if (c=='"'){
            if (inQuotes && i+1 < line.size() && line[i+1] == '"') {
                cur.push_back('"'); ++i;
            } else {
                inQuotes = !inQuotes;
            }
        } else if (c==sep && !inQuotes){
            fields.push_back(cur); cur.clear();
        } else {
            cur.push_back(c);
        }
    }
    fields.push_back(cur);
    return fields;
}

static string join_csv_line(const vector<string>& fields, char sep) {
    string out;
    for (size_t i = 0; i < fields.size(); ++i) {
        string f = fields[i];
        bool needQuotes = f.find(sep) != string::npos || f.find('"') != string::npos || f.find('\n') != string::npos;
        if (needQuotes) {
            string escaped;
            escaped.reserve(f.size()+8);
            for(char c: f){
                if (c == '"') { escaped.push_back('"'); escaped.push_back('"'); }
                else { escaped.push_back(c); }
            }
            out.push_back('"'); out += escaped; out.push_back('"');
        } else {
            out += f;
        }
        if (i+1<fields.size()) out.push_back(sep);
    }
    return out;
}

static string norm_none(string v) {
    v = trim(v);
    string low = to_lower(v);
    if (low == "not presented" || low == "not_presented" || low == "notpresented") { return "None"; }
    return v;
}

static string norm_name(string v) {
    v = norm_none(v);
    if (v == "None") { return v; }
    v = trim(v);
    if (v.empty()) { return "None"; }
    return title_case(v);
}

static string norm_sex(string v) {
    v = norm_none(v);
    if (v == "None") { return v; }
    string l = to_lower(trim(v));
    if (l == "m" || l == "male") return "Male";
    if (l == "f" || l == "female") { return "Female"; }
    return "None";
}

static bool valid_date(int y, int m, int d) {
    if (m < 1 || m > 12 || d < 1 || d > 31 || y < 1) { return false; }
    static int mdays[13] = {0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    int dm = mdays[m];
    bool leap = (y % 4 == 0 && (y % 100 !=0 || y % 400 == 0));
    if (m == 2 && leap) { dm = 29; }
    return d<=dm;
}

static string iso_date_fmt(int y, int m, int d) {
    ostringstream ss;
    ss << setw(4) << setfill('0')<<y<<"-"<<setw(2)<<setfill('0')<<m<<"-"<<setw(2)<<setfill('0')<<d;
    return ss.str();
}

static string norm_document(string v) {
    v = norm_none(v);
    if (v == "None") { return v; }
    string d = digits_only(v);
    if (d.size() == 10) {
        return d.substr(0,4) + " " + d.substr(4);
    }
    return d.empty() ? string("None") : d;
}

static string norm_booking_code(string v) {
    v = norm_none(v);
    if (v == "None") { return v; }
    v = to_upper(trim(v));
    static const regex rx("^[A-Z]{6}$");
    if (regex_match(v, rx)) return v;
    return "None";
}

static string norm_ticket(string v) {
    v = norm_none(v);
    if (v == "None") { return v; }
    string d = digits_only(v);
    return d.empty() ? string("None") : d;
}

static string norm_baggage(string v) {
    v = norm_none(v);
    if (v == "None") { return v; }
    string l = to_lower(trim(v));
    if (l == "transit") return "Transit";
    if (l == "registered") return "Registered";
    if (l == "delayed") return "Delayed";
    return "None";
}

static string norm_date_iso(string v) {
    v = norm_none(v);
    if (v=="None") { return v; }
    v = trim(v);
    if (v.empty()) { return "None"; }

    string s = v;
    for (char &c : s) { if (c=='.' || c=='-') { c = '/'; } }

    int a=0,b=0,c3=0;
    if (sscanf(s.c_str(), "%d/%d/%d", &a, &b, &c3) == 3) {
        int y=0,m=0,d=0;

        if (a > 31) {
            y = a; m = b; d = c3;
        } else if (b > 12) {
            d = a; m = b; y = c3;
        } else if (a > 12) {
            d = a; m = b; y = c3;
        } else {
            m = a; d = b; y = c3;
        }

        if (valid_date(y,m,d)) { return iso_date_fmt(y,m,d); }
    }

    int y=0,m=0,d=0;
    if (sscanf(v.c_str(), "%d-%d-%d", &y,&m,&d)==3 && valid_date(y,m,d))
        return iso_date_fmt(y,m,d);

    return "None";
}

static string norm_birthdate(string v) {
    return norm_date_iso(v);
}

static string norm_time_hm(string v) {
    v = norm_none(v);
    if (v == "None") { return v; }
    int H = 0, M = 0;
    if (sscanf(v.c_str(), "%d:%d", &H,&M)==2 && H>=0 && H<24 && M>=0 && M<60) {
        ostringstream ss; ss<<setw(2)<<setfill('0')<<H<<":"<<setw(2)<<setfill('0')<<M;
        return ss.str();
    }
    return "None";
}

static string norm_flight_number(string v) {
    v = norm_none(v);
    if (v == "None") { return v; }
    v = to_upper(v);
    v.erase(remove_if(v.begin(), v.end(), ::isspace), v.end());
    static const regex rx("^[A-Z]{1,3}[0-9]{1,5}$");
    if (regex_match(v, rx)) { return v; }
    return v;
}

static string norm_codeshare(string v) {
    v = norm_none(v);
    if (v == "None") { return v; }
    string l = to_lower(trim(v));
    if (l == "own") { return "Own"; }
    if (l == "operated") { return "Operated"; }
    return "None";
}

static string norm_destination(string v) {
    v = norm_none(v);
    if (v == "None") { return v; }
    v = trim(v);
    if (v.empty()) { return "None"; }
    return title_case(v);
}

int main(int argc, char** argv) {
    if (argc < 3){
        cerr << "Usage: " << argv[0] << " <input.csv> <output.csv> [delimiter]\n";
        return 1;
    }
    string inPath = argv[1];
    string outPath = argv[2];
    cout << argc << endl;
    char sep = (argc >= 4 && argv[3] && argv[3][0]) ? argv[3][0] : ';';
    cout << sep;

    ifstream fin(inPath);
    if (!fin) {
        cerr << "Cannot open input: " << inPath << "\n";
        return 1;
    }
    ofstream fout(outPath);
    if (!fout) {
        cerr << "Cannot open output: " << outPath << "\n";
        return 1;
    }

    string headerLine;
    if (!getline(fin, headerLine)) {
        cerr << "Empty input\n"; return 1;
    }
    vector<string> headers = split_csv_line(headerLine, ';');
    unordered_map <string, int> idx;
    for (int i = 0; i < (int)headers.size(); ++i) {
        string h = trim(headers[i]);
        idx[h] = i;
    }

    auto col = [&](const string& name)->int {
        auto it = idx.find(name);
        return (it == idx.end()) ? -1 : it->second;
    };

    int cFirstName = col("PassengerFirstName");
    int cSecondName = col("PassengerSecondName");
    int cLastName = col("PassengerLastName");
    int cSex = col("PassengerSex");
    int cBirthDate = col("PassengerBirthDate");
    int cDocument = col("PassengerDocument");
    int cBooking = col("BookingCode");
    int cTicket = col("TicketNumber");
    int cBaggage = col("Baggage");
    int cFlightDate= col("FlightDate");
    int cFlightTime= col("FlightTime");
    int cFlightNum = col("FlightNumber");
    int cCodeShare = col("CodeShare");
    int cDest  = col("Destination");

    fout << join_csv_line(headers, sep) << "\n";

    string line;
    while (getline(fin, line)) {
        vector<string> f = split_csv_line(line, ';');
        if (f.size() < headers.size()) { f.resize(headers.size()); }

        auto get = [&](int i)->string& { return f[i]; };

        auto norm_field = [&](int i, const function <string(string)>& fn) {
            if (i >= 0 && i < (int)f.size()) {
                string v = fn(f[i]);
                f[i] = v;
            }
        };

        for (auto &x: f) { x = norm_none(x); }

        if (cFirstName != -1) { norm_field(cFirstName, norm_name); }
        if (cSecondName != -1) { norm_field(cSecondName, norm_name); }
        if (cLastName != -1) { norm_field(cLastName, norm_name); }

        if (cSex != -1) { norm_field(cSex, norm_sex); }

        if (cBirthDate != -1) { norm_field(cBirthDate, norm_birthdate); }

        if (cDocument != -1) { norm_field(cDocument, norm_document); }

        if (cBooking != -1) { norm_field(cBooking, norm_booking_code); }
        if (cTicket != -1) { norm_field(cTicket, norm_ticket); }

        if (cBaggage != -1) { norm_field(cBaggage,    norm_baggage); }

        if (cFlightDate != -1) { norm_field(cFlightDate, norm_date_iso); }
        if (cFlightTime != -1) { norm_field(cFlightTime, norm_time_hm); }
        if (cFlightNum != -1) { norm_field(cFlightNum, norm_flight_number); }
        if (cCodeShare != -1) { norm_field(cCodeShare, norm_codeshare); }
        if (cDest != -1) { norm_field(cDest, norm_destination); }

        fout << join_csv_line(f, sep) << "\n";
    }

    return 0;
}
