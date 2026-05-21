class HTMLNode():
    def __init__(self, tag: str, value: str, children:list = None, props: dict = None):
        self.tag = tag
        self.value = value
        self.children = children if children is not None else []
        self.props = props

    def to_html(self):
        raise NotImplementedError("to_html method not implemented")


    def props_to_html(self):
        if  not self.props:
            return ""
        attributes = []
        for key, val in self.props.items():
            attributes.append(f' {key}="{val}"')
            
        return "".join(attributes)

    def __repr__(self) -> str:
        return f"HTMLNode({self.tag}, {self.value}, {self.children}, {self.props})"




class LeafNode(HTMLNode):
    def __init__(
        self, tag: str, 
        value: str, 
        props: dict = None):

        super().__init__(tag, value, None, props)
        self.children = None

    def to_html(self):
        if self.value is None:
            raise ValueError("Invalid HTML: LeafNode must have a value")
            
        if not self.tag:
            return self.value
        return f"<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>"

    def __repr__(self) -> str:
        return f"LeafNode({self.tag}, {self.value}, {self.props})"



class ParentNode(HTMLNode):
    def __init__(self,tag: str, children: list, props:dict = None):
        super().__init__(tag, None, children, props)

    def to_html(self) -> str:
       
        if self.tag is None:
            raise ValueError("Invalid HTML: ParentNode must have a tag")
        if self.children is None or len(self.children) == 0:
            raise ValueError("Invalid HTML: ParentNode must have children")

      
        children_html = []
        for child in self.children:
            children_html.append(child.to_html())
            
        compiled_children = "".join(children_html)
        return f"<{self.tag}{self.props_to_html()}>{compiled_children}</{self.tag}>"
    
    def __repr__(self) -> str:
        return f"ParentNode({self.tag},{self.children}, {self.props})"