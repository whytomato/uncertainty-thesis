import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import org.antlr.v4.runtime.*;
import org.wse.modelcopilot.metamodel.generated.kerml.elements.Element;
import org.wse.modelcopilot.text2modelparser.SysmlParserLexer;
import org.wse.modelcopilot.text2modelparser.SysmlParserParser;
import org.wse.modelcopilot.util.text2modelparser.base.CodeFileType;
import org.wse.modelcopilot.util.text2modelparser.base.ModelCodeParser;
import org.wse.modelcopilot.util.text2modelparser.base.ParseUtil;
import org.wse.modelcopilot.util.text2modelparser.base.Scope;
import org.wse.modelcopilot.util.text2modelparser.sysmlv2.SysMLV2File;

class CheckBehavior {
    public static void main(String[] args) throws Exception {
        String text = Files.readString(Path.of(args[0]));
        BaseErrorListener strict = new BaseErrorListener() {
            @Override public void syntaxError(Recognizer<?, ?> recognizer, Object token, int line,
                    int column, String message, RecognitionException cause) {
                throw new IllegalArgumentException("syntax " + line + ":" + column + " " + message);
            }
        };
        var lexer = new SysmlParserLexer(CharStreams.fromString(text));
        lexer.removeErrorListeners();
        lexer.addErrorListener(strict);
        var tokens = new CommonTokenStream(lexer);
        var grammar = new SysmlParserParser(tokens);
        grammar.removeErrorListeners();
        grammar.addErrorListener(strict);
        grammar.rootNamespace();
        if (tokens.LA(1) != Token.EOF) throw new IllegalArgumentException("syntax: trailing tokens");
        var file = new SysMLV2File(text, Path.of(args[0]).getFileName().toString(), CodeFileType.SYSMLV2, false, false,
                new ArrayList<>(), new ArrayList<>(), null, new ArrayList<>());
        var parser = new ModelCodeParser();
        var scope = new Scope();
        boolean library = args.length == 2 && args[1].equals("--library");
        if (library) ParseUtil.INSTANCE.parseLibrary(scope);
        var root = parser.resolveSingleFile(file, List.of(), scope, library);
        if (root == null || !parser.getWarningList().isEmpty())
            throw new IllegalStateException("Unresolved model " + parser.getWarningList());
        System.out.println("RESOLVED " + args[0]);
    }
}